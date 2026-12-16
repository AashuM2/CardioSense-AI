# CardioSense AI 2.0 — research workstation
Stop V1 with Control+C before launching this separate folder. Run `bash` followed by the path to Start.command. The script installs dependencies, waits for the API and opens the local UI. No clinical use.

Digital CSV/TXT/XLSX: ECG column, optional Time_Seconds, explicit sampling rate, units and lead. MLII 360 Hz is the training domain. Lead II and resampling are experimental. No external dataset validation has been performed.

Image/PDF: choose a page, drag a crop around one continuous dark neutral trace on light paper, enter its actual duration and mV per rendered pixel. Minimum 10 seconds and 100 pixels/second. No automatic lead detection, perspective correction or reliable black-grid removal. Rejects incomplete traces; coverage is not proof of accuracy. Use only clean calibrated images; do not guess calibration. Digitization is experimental and may distort morphology. PDF rendering is not native vector extraction. No clinical interpretation.

Session history is memory-only. Reports use browser print-to-PDF. WFDB upload, persistent history, external validation and dependency security audit are not included. Original model and research artifacts retained. Python compilation, shell syntax and synthetic trace extraction/blank rejection tested in build environment; full Next.js build and inference not tested there (training dependencies unavailable). Verify on Mac before submission. Do not expose server publicly.
