// Partner signup form submission
// Sends data to n8n WF-1 webhook

(function () {
  'use strict';

  // Configure your n8n webhook URL here
  // Replace with your actual n8n instance URL
  const WEBHOOK_URL = 'https://n8n.yourcompany.ru/webhook/partner-signup';

  const form = document.getElementById('signup-form');
  const submitBtn = document.getElementById('submit-btn');
  const btnText = document.getElementById('btn-text');
  const btnLoading = document.getElementById('btn-loading');
  const successMessage = document.getElementById('success-message');
  const errorMessage = document.getElementById('error-message');

  if (!form) return;

  form.addEventListener('submit', async function (e) {
    e.preventDefault();

    // Honeypot check
    const trap = form.querySelector('input[name="_trap"]');
    if (trap && trap.value) {
      // Bot detected — silently succeed
      showSuccess();
      return;
    }

    // Collect form data
    const formData = {
      name: getValue('name'),
      email: getValue('email'),
      phone: getValue('phone'),
      company: getValue('company'),
      city: getValue('city'),
      telegram: getValue('telegram'),
      source: 'landing_page',
      utm_source: getParam('utm_source'),
      utm_medium: getParam('utm_medium'),
      utm_campaign: getParam('utm_campaign'),
      ref_code: getParam('ref') || null, // If they came from another partner's link
    };

    // Basic validation
    if (!formData.name || formData.name.length < 2) {
      showError('Пожалуйста, введите ваше имя.');
      return;
    }

    if (!isValidEmail(formData.email)) {
      showError('Пожалуйста, введите корректный email.');
      return;
    }

    // Show loading state
    setLoading(true);
    hideMessages();

    try {
      const response = await fetch(WEBHOOK_URL, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(formData),
      });

      const data = await response.json();

      if (response.ok && data.success) {
        // Success!
        form.style.display = 'none';
        showSuccess();

        // Track event (if analytics available)
        if (typeof window.ym !== 'undefined') {
          window.ym(window.YM_COUNTER_ID, 'reachGoal', 'partner_signup');
        }
        if (typeof window.gtag !== 'undefined') {
          window.gtag('event', 'partner_signup', { event_category: 'referral' });
        }
      } else {
        throw new Error(data.message || 'Server error');
      }
    } catch (err) {
      console.error('Signup error:', err);
      showError();
      setLoading(false);
    }
  });

  function getValue(name) {
    const el = form.querySelector(`[name="${name}"]`);
    return el ? el.value.trim() : '';
  }

  function getParam(name) {
    return new URLSearchParams(window.location.search).get(name) || '';
  }

  function isValidEmail(email) {
    return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
  }

  function setLoading(loading) {
    submitBtn.disabled = loading;
    btnText.style.display = loading ? 'none' : 'inline';
    btnLoading.style.display = loading ? 'inline' : 'none';
  }

  function showSuccess() {
    successMessage.style.display = 'block';
    errorMessage.style.display = 'none';
  }

  function showError(msg) {
    if (msg) {
      errorMessage.querySelector('p').textContent = msg;
    }
    errorMessage.style.display = 'block';
    successMessage.style.display = 'none';
  }

  function hideMessages() {
    successMessage.style.display = 'none';
    errorMessage.style.display = 'none';
  }
})();
