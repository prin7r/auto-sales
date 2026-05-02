/**
 * FirstPromoter Tracking Snippet + UTM Attribution Helpers
 * Implementation 2: FirstPromoter + Make.com + Multi-CRM
 *
 * INSTALLATION:
 * 1. Add the FirstPromoter base snippet (Section A) to your site's <head>
 * 2. Add the signup tracking call (Section B) to your registration success handler
 * 3. Add the payment tracking call (Section C) to your payment success handler
 *
 * Replace YOUR_PUBLIC_KEY with your FirstPromoter public tracking key.
 */

// =============================================================================
// SECTION A: Base FirstPromoter Tracking Snippet
// Add to <head> of every page on your website
// =============================================================================

/*
<!-- FirstPromoter Tracking — paste into <head> -->
<script>
  !function(w){
    var t=w.fpr=w.fpr||function(){(fpr.q=fpr.q||[]).push(arguments)};
    t.q=t.q||[];
    var e=document.createElement("script");
    e.async=!0;
    e.src="https://cdn.firstpromoter.com/fprom.js";
    var n=document.getElementsByTagName("script")[0];
    n.parentNode.insertBefore(e,n);
  }(window);
  fpr("init", {cid: "YOUR_PUBLIC_KEY"});
  fpr("click");
</script>
<!-- End FirstPromoter Tracking -->
*/

// =============================================================================
// SECTION B: Signup / Lead Conversion Tracking
// Call on registration form submit success
// =============================================================================

/**
 * Track a new lead/signup conversion.
 * Call this when a user completes your registration form.
 *
 * @param {string} email - The new user's email address
 * @param {string} [uid] - Optional: your internal user ID for deduplication
 */
function trackSignup(email, uid) {
  if (typeof window.fpr !== 'function') {
    console.warn('[FP_TRACKING] FirstPromoter not loaded yet');
    return;
  }
  window.fpr('referral', {
    email: email,
    uid: uid || email,  // use email as UID if no internal ID yet
  });
  console.log('[FP_TRACKING] Signup tracked for:', email);
}

// Usage example (React / Vue / vanilla JS):
// On registration success:
//   trackSignup(user.email, user.id);

// =============================================================================
// SECTION C: Payment / Paid Conversion Tracking
// Call when a user upgrades to a paid plan
// =============================================================================

/**
 * Track a paid conversion (subscription created or first payment).
 * Call this from your Stripe webhook handler or payment success page.
 *
 * @param {string} email - The customer's email address
 * @param {string} uid - Your internal customer/user ID (must match Stripe customer email)
 * @param {number} amount - Payment amount in cents (USD) or smallest currency unit
 * @param {string} [planId] - Optional: subscription plan ID
 */
function trackPayment(email, uid, amount, planId) {
  if (typeof window.fpr !== 'function') {
    console.warn('[FP_TRACKING] FirstPromoter not loaded yet');
    return;
  }
  window.fpr('referral', {
    email: email,
    uid: uid,
    type: 'purchase',
    amount: amount,
    plan_id: planId || undefined,
  });
  console.log('[FP_TRACKING] Payment tracked:', { email, amount, planId });
}

// =============================================================================
// SECTION D: Coupon Code Redemption Tracking
// If you use coupon codes for referrals (alternative to link tracking)
// =============================================================================

/**
 * Track a referral via coupon code.
 * Call when user enters a referral code at checkout.
 *
 * @param {string} email - The new user's email
 * @param {string} couponCode - The referral coupon code (must match FirstPromoter coupon)
 */
function trackCouponReferral(email, couponCode) {
  if (typeof window.fpr !== 'function') {
    console.warn('[FP_TRACKING] FirstPromoter not loaded yet');
    return;
  }
  window.fpr('referral', {
    email: email,
    coupon: couponCode,
  });
  console.log('[FP_TRACKING] Coupon referral tracked:', { email, couponCode });
}

// =============================================================================
// SECTION E: UTM Attribution Helpers
// Capture and persist UTM params + affiliate ID across page navigation
// =============================================================================

/**
 * Parse UTM params and FirstPromoter ref from the current URL.
 * Stores in sessionStorage so they survive navigation.
 *
 * @returns {Object} attribution data
 */
function captureReferralAttribution() {
  const params = new URLSearchParams(window.location.search);
  const attribution = {
    utm_source: params.get('utm_source') || '',
    utm_medium: params.get('utm_medium') || '',
    utm_campaign: params.get('utm_campaign') || '',
    utm_term: params.get('utm_term') || '',
    utm_content: params.get('utm_content') || '',
    fp_ref: params.get('fpr') || params.get('fp_ref') || '',  // FirstPromoter ref param
    gclid: params.get('gclid') || '',  // Google Click ID
    fbclid: params.get('fbclid') || '',  // Facebook Click ID
    captured_at: new Date().toISOString(),
    landing_page: window.location.pathname,
  };

  // Only store if we have meaningful attribution data
  if (attribution.fp_ref || attribution.utm_source || attribution.gclid) {
    sessionStorage.setItem('referral_attribution', JSON.stringify(attribution));
    console.log('[FP_TRACKING] Attribution captured:', attribution);
  }

  return attribution;
}

/**
 * Retrieve stored attribution data for form submission.
 * Pass returned object as hidden fields in your signup form.
 *
 * @returns {Object|null} stored attribution or null
 */
function getStoredAttribution() {
  const stored = sessionStorage.getItem('referral_attribution');
  if (!stored) return null;
  try {
    return JSON.parse(stored);
  } catch {
    return null;
  }
}

/**
 * Append attribution data to a signup API request body.
 * Call this in your signup API handler to include attribution in user creation.
 *
 * @param {Object} signupPayload - Your existing signup request body
 * @returns {Object} merged payload with attribution data
 */
function enrichSignupWithAttribution(signupPayload) {
  const attribution = getStoredAttribution();
  if (!attribution) return signupPayload;

  return {
    ...signupPayload,
    attribution: {
      utm_source: attribution.utm_source,
      utm_medium: attribution.utm_medium,
      utm_campaign: attribution.utm_campaign,
      fp_ref: attribution.fp_ref,
      landing_page: attribution.landing_page,
    },
  };
}

// =============================================================================
// SECTION F: Auto-initialize on page load
// =============================================================================

// Capture attribution on every page load
if (typeof window !== 'undefined') {
  document.addEventListener('DOMContentLoaded', () => {
    captureReferralAttribution();
  });
}

// =============================================================================
// SECTION G: Backend API tracking (Node.js / server-side)
// Use this for server-side conversion tracking (more reliable than client-side)
// =============================================================================

/*
// Node.js / Express example — call from your payment webhook handler

const axios = require('axios');

async function trackConversionServerSide({ email, uid, amount, currency = 'usd' }) {
  try {
    const response = await axios.post(
      'https://firstpromoter.com/api/v1/track/conversion',
      {
        email,
        uid,
        amount,
        currency,
        // Optional: include the plan ID for subscription tracking
        // plan_id: 'pro_monthly'
      },
      {
        headers: {
          'x-api-key': process.env.FIRSTPROMOTER_API_KEY,
          'Content-Type': 'application/json',
        },
      }
    );
    console.log('[FP_TRACKING] Server-side conversion tracked:', response.data);
    return response.data;
  } catch (error) {
    console.error('[FP_TRACKING] Failed to track conversion:', error.response?.data || error.message);
    throw error;
  }
}

// In your Stripe webhook handler (invoice.paid event):
// await trackConversionServerSide({
//   email: customer.email,
//   uid: customer.id,
//   amount: invoice.amount_paid,
// });
*/

// =============================================================================
// SECTION H: FirstPromoter Webhook Signature Verification
// Use in your Make.com webhook or own backend to verify webhook authenticity
// =============================================================================

/*
// Node.js signature verification for FirstPromoter webhooks

const crypto = require('crypto');

function verifyFirstPromoterWebhook(rawBody, signatureHeader, secret) {
  const expectedSignature = crypto
    .createHmac('sha256', secret)
    .update(rawBody)
    .digest('hex');

  const providedSignature = signatureHeader.replace('sha256=', '');

  const isValid = crypto.timingSafeEqual(
    Buffer.from(expectedSignature, 'hex'),
    Buffer.from(providedSignature, 'hex')
  );

  if (!isValid) {
    throw new Error('[FP_TRACKING] Invalid webhook signature — possible forgery attempt');
  }

  return true;
}

// Express.js example:
// app.post('/webhooks/firstpromoter', express.raw({ type: 'application/json' }), (req, res) => {
//   const sig = req.headers['x-firstpromoter-signature'];
//   verifyFirstPromoterWebhook(req.body, sig, process.env.FIRSTPROMOTER_WEBHOOK_SECRET);
//   const event = JSON.parse(req.body);
//   // Handle event...
//   res.sendStatus(200);
// });
*/

// Export for module systems
if (typeof module !== 'undefined' && module.exports) {
  module.exports = {
    trackSignup,
    trackPayment,
    trackCouponReferral,
    captureReferralAttribution,
    getStoredAttribution,
    enrichSignupWithAttribution,
  };
}
