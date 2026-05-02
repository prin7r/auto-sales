/**
 * Refferq Browser-Side Tracking Pixel
 *
 * Add this script to your website to track affiliate referrals.
 * Reads ?ref= URL parameter and sets a cookie for attribution.
 *
 * Installation:
 *   <script src="/tracking/pixel.js" defer></script>
 *   Or inline in <head> section.
 *
 * The script:
 * 1. Reads ?ref=AFFILIATE_CODE from URL
 * 2. Sets a cookie (90-day default)
 * 3. Sends conversion event to Refferq API on form submit / checkout
 */

(function () {
  'use strict';

  var REFFERQ_API = window.REFFERQ_API_URL || '/api/conversions';
  var COOKIE_NAME = 'rfq_ref';
  var COOKIE_DAYS = parseInt(window.REFFERQ_COOKIE_DAYS || '90');

  // --- Cookie helpers ---
  function setCookie(name, value, days) {
    var expires = '';
    if (days) {
      var date = new Date();
      date.setTime(date.getTime() + (days * 24 * 60 * 60 * 1000));
      expires = '; expires=' + date.toUTCString();
    }
    document.cookie = name + '=' + (value || '') + expires + '; path=/; SameSite=Lax';
  }

  function getCookie(name) {
    var nameEQ = name + '=';
    var ca = document.cookie.split(';');
    for (var i = 0; i < ca.length; i++) {
      var c = ca[i];
      while (c.charAt(0) === ' ') c = c.substring(1, c.length);
      if (c.indexOf(nameEQ) === 0) return c.substring(nameEQ.length, c.length);
    }
    return null;
  }

  // --- Read ?ref= from URL ---
  function getRefCode() {
    var params = new URLSearchParams(window.location.search);
    return params.get('ref') || params.get('affiliate') || params.get('r');
  }

  // --- Set referral cookie on page load ---
  var refCode = getRefCode();
  if (refCode) {
    setCookie(COOKIE_NAME, refCode, COOKIE_DAYS);
    // Also store in sessionStorage for SPAs
    try {
      sessionStorage.setItem(COOKIE_NAME, refCode);
    } catch (e) { /* ignore */ }

    // Log referral arrival
    if (window.console && window.console.log) {
      console.log('[refferq] Referral code captured:', refCode);
    }
  }

  // --- Get current referral code (cookie or session) ---
  function getCurrentRef() {
    var cookieRef = getCookie(COOKIE_NAME);
    var sessionRef = null;
    try { sessionRef = sessionStorage.getItem(COOKIE_NAME); } catch (e) { /* ignore */ }
    return cookieRef || sessionRef;
  }

  // --- Track conversion event ---
  function trackConversion(data) {
    var ref = getCurrentRef();
    if (!ref) return; // No referral — do not track

    var payload = Object.assign({
      referralCode: ref,
      url: window.location.href,
      referrer: document.referrer,
      timestamp: new Date().toISOString(),
      userAgent: navigator.userAgent,
    }, data || {});

    // Use sendBeacon for reliability, fallback to fetch
    var body = JSON.stringify(payload);
    if (navigator.sendBeacon) {
      navigator.sendBeacon(REFFERQ_API, new Blob([body], { type: 'application/json' }));
    } else {
      fetch(REFFERQ_API, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: body,
        keepalive: true,
      }).catch(function () { /* silent fail */ });
    }
  }

  // --- Auto-track form submissions ---
  document.addEventListener('submit', function (e) {
    var form = e.target;
    if (!form || form.tagName !== 'FORM') return;

    // Only track forms with data-refferq="track" attribute
    // Or any form with email input (opt-in lead forms)
    var shouldTrack = form.dataset.refferq === 'track' ||
      form.querySelector('input[type="email"]');

    if (shouldTrack) {
      var emailInput = form.querySelector('input[type="email"]');
      trackConversion({
        type: 'LEAD',
        customerEmail: emailInput ? emailInput.value : '',
        formId: form.id || form.name || 'unknown',
        formAction: form.action || window.location.href,
      });
    }
  }, true);

  // --- Expose global for manual tracking ---
  window.Refferq = {
    track: trackConversion,
    getRef: getCurrentRef,
    setRef: function (code) { setCookie(COOKIE_NAME, code, COOKIE_DAYS); },
    // Track custom events: Refferq.event('trial_started', { plan: 'pro' })
    event: function (eventName, data) {
      trackConversion(Object.assign({ type: 'CUSTOM', event: eventName }, data || {}));
    },
  };

})();
