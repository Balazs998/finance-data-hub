---
title: VBA and Excel
description: "Excel VBA modules for FP&A packs: import a .bas file, save as .xlsm, then flag blank periods, empty Input_ drivers, and formula errors before send-out."
hide:
  - toc
---

<div class="fdh-section fdh-section--vba" markdown>

<header class="fdh-hero">
  <div class="fdh-hero__text">
    <p class="fdh-hero__eyebrow">Section</p>
    <h1>VBA and Excel</h1>
    <p class="fdh-hero__intro">The pack is still finished in Excel. The modules here are standard .bas files: import them, save as .xlsm, and run them yourself. Nothing on this site runs when a workbook opens.</p>
  </div>
  <picture class="fdh-hero__mascot">
    <source media="(max-width: 600px)" srcset="../assets/mascots/section/vba-laptop-phone.webp 1x, ../assets/mascots/section/vba-laptop-phone-2x.webp 2x" type="image/webp">
    <source srcset="../assets/mascots/section/vba-laptop.webp 1x, ../assets/mascots/section/vba-laptop-2x.webp 2x" type="image/webp">
    <img src="../assets/mascots/section/vba-laptop.png" alt="VBA mascot in a green cardigan sitting with an open laptop" width="210" height="260" fetchpriority="high" loading="eager" decoding="async">
  </picture>
</header>

<h2 class="fdh-label">Posts</h2>
<ul class="fdh-cards fdh-cards--few">
  <li><article class="fdh-card fdh-card--start">
    <span class="fdh-start">Start here</span>
    <p class="fdh-card__tools">VBA · Excel</p>
    <h3 class="fdh-card__title"><a href="month-close-checks/">Month-close checks</a></h3>
    <p class="fdh-card__summary">Flag a blank reporting period, empty Input_ drivers and #REF! or #N/A errors before the pack goes out.</p>
    <p class="fdh-card__meta"><span aria-hidden="true">◷</span> 12 min read</p>
    <span class="fdh-card__go" aria-hidden="true">Read →</span>
  </article></li>
  <li><article class="fdh-card">
    <p class="fdh-card__tools">VBA · Outlook</p>
    <h3 class="fdh-card__title"><a href="new-outlook-email/">Your VBA email macro after New Outlook</a></h3>
    <p class="fdh-card__summary">Classic or New Outlook? What to switch to when VBA can't send, and a fallback so no month-end mail is lost.</p>
    <p class="fdh-card__meta"><span aria-hidden="true">◷</span> 5 min read</p>
    <span class="fdh-card__go" aria-hidden="true">Read →</span>
  </article></li>
  <li><article class="fdh-card">
    <p class="fdh-card__tools">VBA · Excel</p>
    <h3 class="fdh-card__title"><a href="vbscript-deprecation/">Is your finance workbook hit by VBScript deprecation?</a></h3>
    <p class="fdh-card__summary">Find the macros that use VBScript RegExp or call a .vbs script before Windows turns VBScript off.</p>
    <p class="fdh-card__meta"><span aria-hidden="true">◷</span> 10 min read</p>
    <span class="fdh-card__go" aria-hidden="true">Read →</span>
  </article></li>
  <li><article class="fdh-card">
    <p class="fdh-card__tools">VBA · Excel</p>
    <h3 class="fdh-card__title"><a href="excel-thin-front-end/">Excel as a thin front end</a></h3>
    <p class="fdh-card__summary">Move P&amp;L and variance into Snowflake views and refresh the workbook with one button.</p>
    <p class="fdh-card__meta"><span aria-hidden="true">◷</span> 20 min read</p>
    <span class="fdh-card__go" aria-hidden="true">Read →</span>
  </article></li>
  <li><article class="fdh-card">
    <p class="fdh-card__tools">VBA · Excel</p>
    <h3 class="fdh-card__title"><a href="locale-safe-conversion/">Locale-safe amounts and dates</a></h3>
    <p class="fdh-card__summary">Convert German and US amount and date text with the file's separators, then tie both March extracts to 284 lines and 1,466,143.86.</p>
    <p class="fdh-card__meta"><span aria-hidden="true">◷</span> 25 min read</p>
    <span class="fdh-card__go" aria-hidden="true">Read →</span>
  </article></li>
</ul>
<p class="fdh-next"><strong>Where the numbers come from:</strong> the <a href="../snowflake/">Snowflake</a> and <a href="../jedox/">Jedox</a> sections build the data these modules check.</p>

<section class="fdh-downloads" aria-labelledby="dl-vba">
  <h2 id="dl-vba">VBA and Excel downloads</h2>
  <ul>
    <li><a href="../files/vba/FPNA_MonthCloseChecks.bas" download="FPNA_MonthCloseChecks.bas" data-goatcounter-click="download-FPNA_MonthCloseChecks.bas" data-goatcounter-title="Download FPNA_MonthCloseChecks.bas" data-goatcounter-no-session="1"><span aria-hidden="true">↓</span> FPNA_MonthCloseChecks.bas</a></li>
    <li><a href="../files/email/SendOrSave.bas" download="SendOrSave.bas" data-goatcounter-click="download-SendOrSave.bas" data-goatcounter-title="Download SendOrSave.bas" data-goatcounter-no-session="1"><span aria-hidden="true">↓</span> SendOrSave.bas</a></li>
    <li><a href="../files/vba/ScanVBScript.bas" download="ScanVBScript.bas" data-goatcounter-click="download-ScanVBScript.bas" data-goatcounter-title="Download ScanVBScript.bas" data-goatcounter-no-session="1"><span aria-hidden="true">↓</span> ScanVBScript.bas</a></li>
    <li><a href="../files/vba/modChecks.bas" download="modChecks.bas" data-goatcounter-click="download-modChecks.bas" data-goatcounter-title="Download modChecks.bas" data-goatcounter-no-session="1"><span aria-hidden="true">↓</span> modChecks.bas</a></li>
    <li><a href="../files/vba/modValidate.bas" download="modValidate.bas" data-goatcounter-click="download-modValidate.bas" data-goatcounter-title="Download modValidate.bas" data-goatcounter-no-session="1"><span aria-hidden="true">↓</span> modValidate.bas</a></li>
    <li><a href="../files/vba/modCleanup.bas" download="modCleanup.bas" data-goatcounter-click="download-modCleanup.bas" data-goatcounter-title="Download modCleanup.bas" data-goatcounter-no-session="1"><span aria-hidden="true">↓</span> modCleanup.bas</a></li>
    <li><a href="../files/thinfront/01_reporting_views.sql" download="01_reporting_views.sql" data-goatcounter-click="download-01_reporting_views.sql" data-goatcounter-title="Download 01_reporting_views.sql" data-goatcounter-no-session="1"><span aria-hidden="true">↓</span> 01_reporting_views.sql</a></li>
    <li><a href="../files/thinfront/02_excel_read_grants_for_admin.sql" download="02_excel_read_grants_for_admin.sql" data-goatcounter-click="download-02_excel_read_grants_for_admin.sql" data-goatcounter-title="Download 02_excel_read_grants_for_admin.sql" data-goatcounter-no-session="1"><span aria-hidden="true">↓</span> 02_excel_read_grants_for_admin.sql</a></li>
    <li><a href="../files/thinfront/FDH_ThinFront.bas" download="FDH_ThinFront.bas" data-goatcounter-click="download-FDH_ThinFront.bas" data-goatcounter-title="Download FDH_ThinFront.bas" data-goatcounter-no-session="1"><span aria-hidden="true">↓</span> FDH_ThinFront.bas</a></li>
    <li><a href="../files/thinfront/BUILD-SPEC.md" download="BUILD-SPEC.md" data-goatcounter-click="download-BUILD-SPEC.md" data-goatcounter-title="Download BUILD-SPEC.md" data-goatcounter-no-session="1"><span aria-hidden="true">↓</span> BUILD-SPEC.md</a></li>
    <li><a href="../files/thinfront/README.md" download="README.md" data-goatcounter-click="download-README.md" data-goatcounter-title="Download README.md" data-goatcounter-no-session="1"><span aria-hidden="true">↓</span> README.md</a></li>
    <li><a href="../files/vba07/FDH_LocaleConvert.bas" download="FDH_LocaleConvert.bas" data-goatcounter-click="download-FDH_LocaleConvert.bas" data-goatcounter-title="Download FDH_LocaleConvert.bas" data-goatcounter-no-session="1"><span aria-hidden="true">↓</span> FDH_LocaleConvert.bas</a></li>
    <li><a href="../files/vba07/FDH_LocaleDemo.bas" download="FDH_LocaleDemo.bas" data-goatcounter-click="download-FDH_LocaleDemo.bas" data-goatcounter-title="Download FDH_LocaleDemo.bas" data-goatcounter-no-session="1"><span aria-hidden="true">↓</span> FDH_LocaleDemo.bas</a></li>
    <li><a href="../files/vba07/locale_fixture.csv" download="locale_fixture.csv" data-goatcounter-click="download-locale_fixture.csv" data-goatcounter-title="Download locale_fixture.csv" data-goatcounter-no-session="1"><span aria-hidden="true">↓</span> locale_fixture.csv</a></li>
    <li><a href="../files/vba07/erp_extract_2026-03_us.csv" download="erp_extract_2026-03_us.csv" data-goatcounter-click="download-erp_extract_2026-03_us.csv" data-goatcounter-title="Download erp_extract_2026-03_us.csv" data-goatcounter-no-session="1"><span aria-hidden="true">↓</span> erp_extract_2026-03_us.csv</a></li>
    <li><a href="../files/vba07/erp_extract_2026-03_de.csv" download="erp_extract_2026-03_de.csv" data-goatcounter-click="download-erp_extract_2026-03_de.csv" data-goatcounter-title="Download erp_extract_2026-03_de.csv" data-goatcounter-no-session="1"><span aria-hidden="true">↓</span> erp_extract_2026-03_de.csv</a></li>
    <li><a href="../files/vba07/README.md" download="README.md" data-goatcounter-click="download-README.md" data-goatcounter-title="Download README.md" data-goatcounter-no-session="1"><span aria-hidden="true">↓</span> README.md</a></li>
  </ul>
  <p class="fdh-downloads__all"><a href="../downloads/">All downloads →</a></p>
</section>

</div>
