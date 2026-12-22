// Cookie-free pageviews. No replay, autocapture, form data or person profiles.
(function () {
  var config = document.currentScript.dataset;
  var useProxy = window.location.hostname === "lvtd.dev" && config.host === "https://us.i.posthog.com";
  var host = useProxy ? "https://e.lvtd.dev" : config.host;
  var sdk = document.createElement("script");
  sdk.src = host.replace(".i.posthog.com", "-assets.i.posthog.com") + "/static/array.js";
  sdk.async = true;
  sdk.crossOrigin = "anonymous";
  sdk.onload = function () {
    if (!window.posthog) return;
    window.posthog.init(config.token, {
      api_host: host,
      ui_host: useProxy ? "https://us.posthog.com" : undefined,
      persistence: "localStorage",
      persistence_name: "lvtd-site-analytics",
      person_profiles: "never",
      autocapture: false,
      capture_pageview: true,
      capture_pageleave: true,
      capture_exceptions: false,
      capture_dead_clicks: false,
      capture_performance: { web_vitals: true, network_timing: false },
      disable_session_recording: true,
      disable_surveys: true,
      enable_heatmaps: false,
      advanced_disable_flags: true,
    });
  };
  document.head.appendChild(sdk);
})();
