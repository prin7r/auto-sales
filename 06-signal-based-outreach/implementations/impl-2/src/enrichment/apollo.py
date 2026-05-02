"""
Apollo.io company enrichment client.
Used to check ICP fit of new company when a champion changes jobs.
"""
import structlog
import httpx
from typing import Optional
from tenacity import retry, stop_after_attempt, wait_exponential

from src.config import get_settings
from src.signals.models import EnrichedCompany

logger = structlog.get_logger(__name__)
settings = get_settings()


class ApolloClient:
    """Wraps Apollo.io API for company enrichment."""

    def __init__(self):
        self._base = settings.apollo_api_base
        self._key = settings.apollo_api_key

    def is_configured(self) -> bool:
        return bool(self._key)

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def enrich_company(
        self,
        domain: str = "",
        company_name: str = "",
    ) -> Optional[EnrichedCompany]:
        """
        Enrich company data and compute ICP score.
        Returns EnrichedCompany or None if not found.
        """
        if not self.is_configured():
            logger.warning("[CHAMPION_TRACKER_APOLLO] Not configured, skipping enrichment")
            return None

        if not domain and not company_name:
            return None

        payload = {"api_key": self._key}
        if domain:
            payload["domain"] = domain
        if company_name:
            payload["name"] = company_name

        try:
            async with httpx.AsyncClient(timeout=15) as client:
                resp = await client.post(
                    f"{self._base}/organizations/enrich",
                    json=payload,
                )
                if resp.status_code == 404:
                    logger.info("[CHAMPION_TRACKER_APOLLO] Company not found", domain=domain)
                    return None
                resp.raise_for_status()
                data = resp.json()
        except httpx.HTTPStatusError as exc:
            logger.error("[CHAMPION_TRACKER_APOLLO] HTTP error", status=exc.response.status_code, domain=domain)
            return None

        org = data.get("organization", {})
        if not org:
            return None

        company = EnrichedCompany(
            name=org.get("name", company_name),
            domain=org.get("primary_domain", domain),
            industry=org.get("industry"),
            employee_count=org.get("estimated_num_employees"),
            country=org.get("country"),
            linkedin_url=org.get("linkedin_url"),
            description=org.get("short_description", "")[:300] if org.get("short_description") else None,
        )

        company.icp_score, company.icp_fit = self._score_icp(company)

        logger.debug(
            "[CHAMPION_TRACKER_APOLLO] Company enriched",
            name=company.name,
            employees=company.employee_count,
            industry=company.industry,
            icp_score=company.icp_score,
        )
        return company

    def _score_icp(self, company: EnrichedCompany) -> tuple[int, bool]:
        """
        Score company ICP fit on 0-10 scale.
        Returns (score, is_fit).
        """
        score = 0

        # Company size score (4 points)
        employees = company.employee_count or 0
        if settings.icp_min_employees <= employees <= settings.icp_max_employees:
            score += 4
        elif employees > settings.icp_max_employees:
            score += 2  # Too large but worth trying
        elif 10 <= employees < settings.icp_min_employees:
            score += 1  # Too small

        # Industry match (4 points)
        industry_lower = (company.industry or "").lower()
        for icp_ind in settings.icp_industries_list:
            if icp_ind.lower() in industry_lower:
                score += 4
                break
        else:
            # Partial keyword match
            marketing_keywords = ["market", "ecomm", "retail", "digital", "tech", "saas"]
            if any(kw in industry_lower for kw in marketing_keywords):
                score += 2

        # Country / market bonus (2 points)
        country = (company.country or "").lower()
        if "russia" in country or "россия" in country or country == "ru":
            score += 2
        elif company.country in ["US", "GB", "DE", "AE", "IN", "BR"]:
            score += 1

        is_fit = score >= settings.icp_min_score
        return min(score, 10), is_fit

    async def find_contact_at_company(
        self,
        full_name: str,
        company_domain: str,
    ) -> Optional[dict]:
        """
        Try to find updated contact info (email, LinkedIn) after job change.
        Returns Apollo person record or None.
        """
        if not self.is_configured():
            return None

        payload = {
            "api_key": self._key,
            "q_person_name": full_name,
            "q_organization_domains": [company_domain],
            "page": 1,
            "per_page": 1,
        }

        try:
            async with httpx.AsyncClient(timeout=15) as client:
                resp = await client.post(
                    f"{self._base}/mixed_people/search",
                    json=payload,
                )
                resp.raise_for_status()
                data = resp.json()

            people = data.get("people", [])
            if people:
                person = people[0]
                logger.debug(
                    "[CHAMPION_TRACKER_APOLLO] Found person at new company",
                    name=full_name,
                    company=company_domain,
                    email=bool(person.get("email")),
                )
                return person
        except Exception as exc:
            logger.error("[CHAMPION_TRACKER_APOLLO] Person search error", error=str(exc))

        return None
