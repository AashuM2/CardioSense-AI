# CardioSense AI 2.1 — research release candidate

Original trained model retained. Verified INCART evaluation and original audit/build evidence are included in backend/artifacts/validation. The research dashboard now displays external results. External standard Lead II differs from MLII; 65.38% reference classification and 42.63% macro F1 do not establish clinical reliability. S/F precision is particularly poor. Unmatched predictions are excluded from external classification metrics. No tuning on INCART was performed.

Dependency changes target the exact uploaded audit: Next 16.5.1, ECharts 6.1.0 and PostCSS >8.5.22 <9. These are proposed remediation versions, not a verified clean audit. Run `bash Check.command` to install, audit, build and repeat backend regression checks without repeating INCART downloads. Send Desktop/CardioSense_Release_Check.zip. Run `bash Start.command` to launch locally after successful checks. Do not use for diagnosis.

Real clinical image/PDF paired validation and independent classifier improvement remain open. Image/PDF digitization is experimental and manually calibrated. No new accuracy claims. Previous production build applies to 2.0 only.

Final presentation package: approved sidebar signature, no version label, decorative ECG animation with reduced-motion support, live health polling, and production-mode startup. The upgraded dependency build/audit still requires local execution. The earlier successful build and audit evidence are retained, not represented as current. Real paired hospital ECG validation remains open. This is a research prototype, not a diagnostic device.
