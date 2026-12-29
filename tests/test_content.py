import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ContentTests(unittest.TestCase):
    def test_jedox_account_code_matches_the_sample(self):
        article = (ROOT / "docs/jedox/management-report-export.md").read_text()
        sample = (ROOT / "docs/files/jedox/mgmt_report_export_sample.csv").read_text()
        self.assertNotIn("A_4000", article)
        self.assertIn("4000", article)
        self.assertIn(",4000,", sample)
        self.assertIn("subset filter", article)
        self.assertIn("Base elements only", article)
        self.assertNotIn("run that same subset", article)

    def test_snowflake_blank_codes_and_unmapped_accounts(self):
        article = (ROOT / "docs/snowflake/month-end-actuals.md").read_text()
        sql = (ROOT / "docs/files/sql/gl_actuals_pnl.sql").read_text()
        self.assertIn("NULLIF(TRIM(l.entity_code), '')", sql)
        self.assertIn("NULLIF(TRIM(l.cost_center_code), '')", sql)
        elimination = "COALESCE(NULLIF(TRIM(l.entity_code), ''), '(none)') NOT IN ('E900')"
        self.assertIn("COALESCE(NULLIF(TRIM(l.entity_code), ''), '(none)')", sql)
        self.assertIn("NOT IN ('E900')", sql)
        self.assertIn(elimination, article)
        self.assertIn("ORDER BY loaded_at DESC, load_id DESC", sql)
        self.assertIn("load_id is your own load or batch id.", sql)
        self.assertIn("inner join to `DIM_ACCOUNT`", article)
        self.assertIn("empty string", article)

    def test_value_email_code_blocks_match_the_groovy_download(self):
        article = (ROOT / "docs/jedox/automated-value-emails.md").read_text(encoding="utf-8")
        script = (ROOT / "docs/files/email/send_value_emails.groovy").read_text(encoding="utf-8")
        blocks = re.findall(r"```groovy\n(.*?)```", article, re.S)
        excerpts = [block for block in blocks if block in script]
        self.assertEqual(len(blocks), 5)
        self.assertEqual(len(excerpts), 4)
        for block in excerpts:
            self.assertIn(block, script)
        self.assertNotIn("testMode    =", article)
        self.assertNotIn("testMode    =", script)
        self.assertNotIn("account   :", article)
        self.assertNotIn("account   :", script)

    def test_rewritten_posts_keep_labels_and_one_warehouse_note(self):
        plan = (ROOT / "docs/snowflake/plan-vs-actuals.md").read_text(encoding="utf-8")
        load = (ROOT / "docs/jedox/snowflake-to-jedox.md").read_text(encoding="utf-8")
        relational = (ROOT / "docs/jedox/relational-extracts.md").read_text(encoding="utf-8")
        sql = (ROOT / "docs/files/sql/plan_vs_actual.sql").read_text(encoding="utf-8")

        self.assertEqual(plan.count('!!! info "Why SYSADMIN here"'), 1)
        self.assertEqual(
            plan.count(
                "`JEDOX_ETL_WH` is created in the "
                "[From Snowflake to Jedox](../jedox/snowflake-to-jedox.md) post; "
                "use any warehouse you can use."
            ),
            1,
        )
        self.assertNotIn("-- JEDOX_ETL_WH is created", plan)
        self.assertEqual(
            sql.count(
                "-- JEDOX_ETL_WH is created in the Snowflake to Jedox post; "
                "use any warehouse you can use."
            ),
            1,
        )

        self.assertIn(
            'title: "Plan vs actuals in Snowflake SQL"',
            plan,
        )
        self.assertIn("FULL OUTER JOIN", plan.split("---", 2)[1])
        self.assertIn('social_image: plan-vs-actuals.png', plan)
        self.assertIn('<p class="post-meta">Snowflake</p>', plan)
        self.assertIn('social_image: snowflake-to-jedox.png', load)
        self.assertIn('<p class="post-meta">Snowflake · Jedox</p>', load)
        self.assertIn('social_image: relational-extracts.png', relational)
        self.assertIn('<p class="post-meta">Snowflake · Jedox</p>', relational)
        self.assertIn('src="../02-join-coverage.svg"', plan)
        self.assertIn('src="../01-pipeline-diagram.svg"', load)
        self.assertIn('src="../relational-extract-diagram.svg"', relational)

        for page, labels in {
            plan: (
                "[[download:samples/fact_budget.csv|Download fact_budget.csv]]",
                "[[download:samples/fact_actuals.csv|Download fact_actuals.csv (610 rows)]]",
                "[[download:samples/dim_account.csv|Download dim_account.csv]]",
                "[[download:samples/dim_cost_center.csv|Download dim_cost_center.csv]]",
                "[[download:samples/load_snowflake.sql|Download load_snowflake.sql]]",
                "[[download:samples/README.md|Download README.md (sample data)]]",
                "[[download:sql/plan_vs_actual.sql|Download plan_vs_actual.sql]]",
            ),
            load: (
                "[[download:samples/dim_cost_center.csv|Download dim_cost_center.csv]]",
                "[[download:samples/dim_account.csv|Download dim_account.csv]]",
                "[[download:samples/fact_actuals.csv|Download fact_actuals.csv (610 rows)]]",
                "[[download:samples/fact_budget.csv|Download fact_budget.csv]]",
                "[[download:samples/load_snowflake.sql|Download load_snowflake.sql]]",
            ),
            relational: (
                "[[download:relational/v_fact_actuals.sql|Download v_fact_actuals.sql]]",
                "[[download:relational/v_fact_actuals.sql|Download v_fact_actuals.sql (setup view and grant)]]",
                "[[download:relational/relational_extract_actuals.sql|Download relational_extract_actuals.sql]]",
                "[[download:relational/v_jedox_actuals_by_group.sql|Download v_jedox_actuals_by_group.sql (optional view)]]",
                "[[download:relational/query_history_lookup.sql|Download query_history_lookup.sql]]",
                "[[download:samples/fact_actuals.csv|Download fact_actuals.csv (610 rows)]]",
                "[[download:samples/load_snowflake.sql|Download load_snowflake.sql]]",
            ),
        }.items():
            found = re.findall(r"\[\[download:[^\]]+\]\]", page)
            self.assertEqual(tuple(found), labels)

        for figure in (
            "14,896.50",
            "14,968,531.49",
            "15,431,676.59",
            "2,284,689.40",
            "500000",
            "CC3010",
            "CC6000",
            "701",
            "696",
            "605",
            "91",
        ):
            self.assertIn(figure, plan)
        for figure in ("1,466,143.86", "58", "2026-03"):
            self.assertIn(figure, load)
            self.assertIn(figure, relational)

    def test_month_end_snapshots_stay_distinct_and_ungranted(self):
        page = (ROOT / "docs/snowflake/month-end-snapshots.md").read_text(encoding="utf-8")
        actuals = (ROOT / "docs/snowflake/month-end-actuals.md").read_text(encoding="utf-8")
        self.assertIn('title: "Month-end snapshots vs Time Travel"', page)
        self.assertIn("social_image: month-end-snapshots.png", page)
        self.assertIn('<p class="post-meta">Snowflake</p>', page)
        self.assertIn('class="docs-note"', page)
        self.assertIn("Time Travel defaults to **1 day**", page)
        self.assertIn("makes a **new** object", page)
        self.assertIn("**Business Critical or higher**", page)
        self.assertIn("Backups](https://docs.snowflake.com/en/user-guide/backups)", page)
        self.assertIn("month-end-snapshots-timeline.svg", page)
        self.assertIn("Swipe to see the full diagram", page)
        self.assertIn("[Month-end actuals](month-end-actuals.md)", page)
        self.assertNotIn("gl_actuals_pnl.sql", page)
        self.assertNotIn("FINANCE.GL_JOURNAL_LINE", page)
        self.assertNotIn("status:", page.lower())
        self.assertNotIn("DRAFT", page)
        self.assertNotIn("Flake", page)
        self.assertNotIn("Siemens", page)
        self.assertIn("month-end actuals", actuals.lower())
        labels = (
            "[[download:samples/fact_actuals.csv|Download fact_actuals.csv (610 rows)]]",
            "[[download:samples/load_snowflake.sql|Download load_snowflake.sql]]",
            "[[download:snapshots/01_fact_actuals_snapshot_ddl.sql|Download 01_fact_actuals_snapshot_ddl.sql]]",
            "[[download:snapshots/02_seed_late_posting.sql|Download 02_seed_late_posting.sql]]",
            "[[download:snapshots/03_take_snapshot.sql|Download 03_take_snapshot.sql]]",
            "[[download:snapshots/04_v_snapshot_vs_current.sql|Download 04_v_snapshot_vs_current.sql]]",
            "[[download:snapshots/05_compare_query.sql|Download 05_compare_query.sql]]",
            "[[download:snapshots/README.md|Download README.md]]",
        )
        found = re.findall(r"\[\[download:[^\]]+\]\]", page)
        self.assertEqual(tuple(found), labels)
        pack = ROOT / "docs/files/snapshots"
        for path in pack.rglob("*"):
            if not path.is_file():
                continue
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("Siemens", text, path.name)
            self.assertNotRegex(text, r"(?im)^[ \t]*GRANT\b", path.name)
            self.assertNotIn("JEDOX_ETL_ROLE TO", text, path.name)
        nav = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
        self.assertLess(
            nav.index("snowflake/plan-vs-actuals.md"),
            nav.index("snowflake/month-end-snapshots.md"),
        )
        self.assertLess(
            nav.index("snowflake/month-end-actuals.md"),
            nav.index("snowflake/month-end-snapshots.md"),
        )

    def test_excel_thin_front_end_keeps_reviewed_numbers_and_proposed_grants(self):
        page = (ROOT / "docs/vba/excel-thin-front-end.md").read_text(encoding="utf-8")
        views = (ROOT / "docs/files/thinfront/01_reporting_views.sql").read_text(encoding="utf-8")
        grants = (ROOT / "docs/files/thinfront/02_excel_read_grants_for_admin.sql").read_text(
            encoding="utf-8"
        )
        module = (ROOT / "docs/files/thinfront/FDH_ThinFront.bas").read_text(encoding="utf-8")
        spec = (ROOT / "docs/files/thinfront/BUILD-SPEC.md").read_text(encoding="utf-8")
        readme = (ROOT / "docs/files/thinfront/README.md").read_text(encoding="utf-8")
        index = (ROOT / "docs/vba/index.md").read_text(encoding="utf-8")
        nav = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")

        self.assertIn(
            'title: "Excel as a thin front end for Snowflake"',
            page,
        )
        self.assertIn(
            "Move P&L and variance logic into two FDH_DEMO Snowflake views",
            page,
        )
        self.assertIn("social_image: excel-thin-front-end.png", page)
        self.assertIn('<p class="post-meta">VBA · Intermediate · ~20 min</p>', page)
        self.assertIn('class="docs-note"', page)
        self.assertNotIn("hasn't been built yet", page)
        self.assertNotIn("pristine", page)
        self.assertIn("FDH_DEMO", page)
        self.assertNotIn("DRAFT v0.3", page)
        self.assertNotIn("VBA Pro", page)
        self.assertNotIn("keypair-migration", page)
        self.assertNotIn("Key-pair auth for service users", page)
        self.assertIn("https://docs.snowflake.com/en/user-guide/key-pair-auth", page)
        self.assertIn("../snowflake/plan-vs-actuals.md", page)
        self.assertIn("02_excel_read_grants_for_admin.sql", page)
        self.assertIn("commented out", page)
        self.assertIn("An admin reviews and runs these grants.", page)
        self.assertIn("as table `tVarianceByCC` on sheet Variance", page)
        self.assertIn("../files/samples/dim_account.csv", page)
        self.assertIn("../files/samples/dim_cost_center.csv", page)
        self.assertIn("../files/samples/load_snowflake.sql", page)
        self.assertIn("DIM_ACCOUNT", page)
        self.assertIn("DIM_COST_CENTER", page)
        for banned in (
            "Flake",
            "Security Guard",
            "Grok Bot",
            "VBA Pro",
            "Sample Data Steward",
            "brief-06",
            "Post 02",
        ):
            self.assertNotIn(banned, page)

        for figure in (
            "96 (88 with actuals, 8 budget-only for 2026-09)",
            '144 (132 with actuals, 12 "No actuals yet" for 2026-09)',
            "15,446,573.09 / 17,253,220.89",
            "actual 229,693.47, budget 223,769.38, variance +5,924.09 (favourable)",
            "actual 1,236,450.39, budget 1,207,184.99, variance +29,265.40 (unfavourable)",
            "229,693.47 + 1,236,450.39 = 1,466,143.86",
            "fact_actuals.csv",
            "610 rows",
            "696 rows",
        ):
            self.assertIn(figure, page)
        for figure in (
            "expect 96 rows (88 with actuals, 8 budget-only for 2026-09)",
            "expect 144 rows (132 with actuals, 12 'No actuals yet' for 2026-09)",
            "REVENUE 229,693.47 vs 223,769.38 (+5,924.09)",
            "EXPENSE 1,236,450.39 vs 1,207,184.99 (+29,265.40)",
            "expect actual 15,446,573.09, budget 17,253,220.89",
        ):
            self.assertIn(figure, views)
        self.assertIn("USE SCHEMA FDH_DEMO.SAMPLE;", views)
        self.assertIn("CREATE OR REPLACE VIEW V_PNL_MONTHLY AS", views)
        self.assertIn("CREATE OR REPLACE VIEW V_VARIANCE_BY_CC AS", views)
        self.assertNotRegex(views, r"(?im)^[ \t]*(GRANT|REVOKE)\b")

        self.assertTrue(
            grants.startswith(
                "-- Grants for an admin. This pack does not run them; an admin reviews and runs them once."
            )
        )
        self.assertNotIn("NOT approved yet", grants)
        self.assertNotIn("Reviewed by", grants)
        self.assertNotIn("Security Guard must approve before ship", grants)
        self.assertIn(
            "Keep the private key file outside the workbook's folder and any synced, shared or Git folder, and encrypt it with a passphrase.",
            page,
        )
        self.assertIn(
            "`WriteLog` (5 cells to the RefreshLog sheet) is in the downloadable module.",
            page,
        )
        self.assertIn("Views only; no table grants.", grants)
        self.assertIn("FDH_DEMO.SAMPLE.V_PNL_MONTHLY", grants)
        self.assertIn("FDH_DEMO.SAMPLE.V_VARIANCE_BY_CC", grants)
        self.assertIn("EXCEL_READ_ROLE", grants)
        for line in grants.splitlines():
            if re.search(r"\b(GRANT|REVOKE|USE ROLE)\b", line):
                self.assertTrue(line.lstrip().startswith("--"), line)
        self.assertNotIn("JEDOX_ETL_ROLE", grants)
        self.assertNotIn("JEDOX_ETL_ROLE", views)

        self.assertIn('Attribute VB_Name = "FDH_ThinFront"', module)
        self.assertIn("fictional FDH_DEMO data", module)
        self.assertIn("Add a sheet named RefreshLog first.", module)
        self.assertIn("Private Function SheetExists", module)
        self.assertIn("no Declare / PtrSafe is needed", module)
        self.assertNotRegex(module, r"(?im)^[ \t]*(Private |Public )?Declare\b")
        self.assertIn("Workbook not built yet.", spec)
        self.assertNotIn("Status: PROPOSED", spec)
        self.assertIn("15,446,573.09", spec)
        self.assertIn("17,253,220.89", spec)
        self.assertIn('expect 12', spec)
        self.assertIn("tVarianceByCC on sheet Variance", spec)
        self.assertTrue(readme.startswith("# Thin front end pack (fictional FDH_DEMO data)"))
        self.assertIn("0. Load the samples with load_snowflake.sql.", readme)
        self.assertIn("02_excel_read_grants_for_admin.sql", readme)
        self.assertIn("An admin reviews and runs these grants.", readme)

        labels = (
            "[[download:samples/dim_account.csv|Download dim_account.csv]]",
            "[[download:samples/dim_cost_center.csv|Download dim_cost_center.csv]]",
            "[[download:samples/load_snowflake.sql|Download load_snowflake.sql]]",
            "[[download:thinfront/01_reporting_views.sql|Download 01_reporting_views.sql]]",
            "[[download:thinfront/02_excel_read_grants_for_admin.sql|Download 02_excel_read_grants_for_admin.sql]]",
            "[[download:thinfront/FDH_ThinFront.bas|Download FDH_ThinFront.bas]]",
            "[[download:thinfront/BUILD-SPEC.md|Download BUILD-SPEC.md]]",
            "[[download:thinfront/README.md|Download README.md]]",
        )
        found = re.findall(r"\[\[download:[^\]]+\]\]", page)
        self.assertEqual(tuple(found), labels)
        self.assertNotIn(".xlsm", " ".join(labels))
        pack = ROOT / "docs/files/thinfront"
        self.assertEqual(
            sorted(path.name for path in pack.iterdir() if path.is_file()),
            [
                "01_reporting_views.sql",
                "02_excel_read_grants_for_admin.sql",
                "BUILD-SPEC.md",
                "FDH_ThinFront.bas",
                "README.md",
            ],
        )
        for path in pack.iterdir():
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("Siemens", text, path.name)
            self.assertIn("FDH_DEMO", text, path.name)
            for banned in (
                "Flake",
                "Security Guard",
                "Grok Bot",
                "VBA Pro",
                "Sample Data Steward",
                "brief-06",
                "Post 02",
                "post 02",
            ):
                self.assertNotIn(banned, text, path.name)
        self.assertIn('href="excel-thin-front-end/"', index)
        self.assertIn("02_excel_read_grants_for_admin.sql", index)
        self.assertLess(
            nav.index("vba/month-close-checks.md"),
            nav.index("vba/excel-thin-front-end.md"),
        )



    def test_fx_rate_lock_keeps_fictional_totals_and_numeric_downloads(self):
        page = (ROOT / "docs/snowflake/fx-rate-lock.md").read_text(encoding="utf-8")
        teaser = (ROOT / "docs/snowflake/asof-join.md").read_text(encoding="utf-8")
        self.assertIn(
            'title: "Snowflake FX rate lock for month-end close"',
            page,
        )
        self.assertIn("social_image: fx-rate-lock.png", page)
        self.assertIn('<p class="post-meta">Snowflake</p>', page)
        self.assertIn('class="docs-note"', page)
        self.assertIn("fx-rate-lookup-diagram.svg", page)
        self.assertIn("Swipe to see the full diagram", page)
        self.assertIn("](month-end-snapshots.md)", page)
        self.assertIn("](asof-join.md)", teaser and page)
        self.assertIn("](fx-rate-lock.md)", teaser)
        for figure in (
            "1,466,143.86",
            "1,629,048.72",
            "1,629,048.73",
            "1,611,147.13",
            "0.9000",
            "0.900000",
            "0.9100",
            "0.910000",
            "1.0000",
            "1111.11",
            "2026-03",
            "2026-05",
            "2026-03-17",
            "58",
            "610",
        ):
            self.assertIn(figure, page)
        self.assertIn("1111.11", teaser)
        self.assertIn(
            "Every total was recomputed from the sample CSVs.",
            page,
        )
        self.assertNotIn("status:", page.lower())
        self.assertNotIn("DRAFT", page)
        self.assertNotIn("Siemens", page)
        self.assertIn("social_image: asof-join.png", teaser)
        labels = (
            "[[download:samples/fact_actuals.csv|Download fact_actuals.csv (610 rows)]]",
            "[[download:samples/load_snowflake.sql|Download load_snowflake.sql]]",
            "[[download:fx/01_fx_rate_daily_ddl.sql|Download 01_fx_rate_daily_ddl.sql]]",
            "[[download:fx/02_fx_rate_period_ddl.sql|Download 02_fx_rate_period_ddl.sql]]",
            "[[download:fx/03_seed_fx_rates.sql|Download 03_seed_fx_rates.sql]]",
            "[[download:fx/04_v_fx_missing_rates.sql|Download 04_v_fx_missing_rates.sql]]",
            "[[download:fx/05_asof_join_convert.sql|Download 05_asof_join_convert.sql]]",
            "[[download:fx/06_period_lock_and_snapshot.sql|Download 06_period_lock_and_snapshot.sql]]",
            "[[download:fx/07_restate_after_lock_demo.sql|Download 07_restate_after_lock_demo.sql]]",
            "[[download:fx/README.md|Download README.md]]",
        )
        found = re.findall(r"\[\[download:[^\]]+\]\]", page)
        self.assertEqual(tuple(found), labels)
        pack = ROOT / "docs/files/fx"
        names = sorted(path.name for path in pack.iterdir() if path.is_file())
        self.assertEqual(
            names,
            [
                "01_fx_rate_daily_ddl.sql",
                "02_fx_rate_period_ddl.sql",
                "03_seed_fx_rates.sql",
                "04_v_fx_missing_rates.sql",
                "05_asof_join_convert.sql",
                "06_period_lock_and_snapshot.sql",
                "07_restate_after_lock_demo.sql",
                "README.md",
            ],
        )
        for path in pack.iterdir():
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("Siemens", text, path.name)
            self.assertNotRegex(text, r"(?im)^[ \t]*GRANT\b", path.name)
        nav = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
        self.assertLess(
            nav.index("snowflake/month-end-snapshots.md"),
            nav.index("snowflake/fx-rate-lock.md"),
        )
        self.assertLess(
            nav.index("snowflake/fx-rate-lock.md"),
            nav.index("snowflake/asof-join.md"),
        )

    def test_cash_runway_keeps_fictional_motors_and_numeric_downloads(self):
        page = (ROOT / "docs/snowflake/automaker-13-week-cash-runway.md").read_text(encoding="utf-8")
        self.assertIn(
            'title: "13-week cash forecast and runway in Snowflake"',
            page,
        )
        self.assertIn("social_image: automaker-13-week-cash-runway.png", page)
        self.assertIn(
            '<p class="post-meta">Snowflake · Intermediate · ~25 min · Automaker series</p>',
            page,
        )
        self.assertIn('class="docs-note"', page)
        self.assertIn("cash-runway-13w.svg", page)
        self.assertIn("Swipe to see the full diagram", page)
        self.assertIn("](month-end-snapshots.md)", page)
        self.assertIn("FDH_DEMO.MOTORS", page)
        self.assertIn("FDH Motors", page)
        for figure in (
            "4,000,000.00",
            "1,500,000.00",
            "158",
            "146",
            "13,604,777.09",
            "14,383,187.74",
            "3,221,589.35",
            "1,228,558.33",
            "4,741,467.15",
            "2026-09-07",
            "CF0006",
            "CF0064",
            "-190,457.04",
        ):
            self.assertIn(figure, page)
        self.assertNotIn("status:", page.lower())
        self.assertNotIn("DRAFT", page)
        self.assertNotIn("Siemens", page)
        self.assertNotIn("/workspace/", page)
        labels = (
            "[[download:cash13/01_cash_tables_ddl_load.sql|Download 01_cash_tables_ddl_load.sql]]",
            "[[download:cash13/02_v_cash_flow_week.sql|Download 02_v_cash_flow_week.sql]]",
            "[[download:cash13/03_v_cash_13w.sql|Download 03_v_cash_13w.sql]]",
            "[[download:cash13/04_v_cash_runway.sql|Download 04_v_cash_runway.sql]]",
            "[[download:cash13/05_v_cash_week1_avf.sql|Download 05_v_cash_week1_avf.sql]]",
            "[[download:cash13/06_v_receipt_slip.sql|Download 06_v_receipt_slip.sql]]",
            "[[download:cash13/07_checks.sql|Download 07_checks.sql]]",
            "[[download:cash13/README.md|Download README.md (SQL pack)]]",
            "[[download:samples/motors/cash_opening.csv|Download cash_opening.csv]]",
            "[[download:samples/motors/cash_flow.csv|Download cash_flow.csv]]",
            "[[download:samples/motors/cash_scenario.csv|Download cash_scenario.csv]]",
            "[[download:samples/motors/liquidity_floor.csv|Download liquidity_floor.csv]]",
            "[[download:samples/motors/load_motors.sql|Download load_motors.sql]]",
            "[[download:samples/motors/README.md|Download README.md (sample pack)]]",
            "[[download:samples/motors/bom.csv|Download bom.csv]]",
            "[[download:samples/motors/capex_actual.csv|Download capex_actual.csv]]",
            "[[download:samples/motors/capex_commit.csv|Download capex_commit.csv]]",
            "[[download:samples/motors/capex_project.csv|Download capex_project.csv]]",
            "[[download:samples/motors/close_task.csv|Download close_task.csv]]",
            "[[download:samples/motors/dim_market.csv|Download dim_market.csv]]",
            "[[download:samples/motors/dim_model.csv|Download dim_model.csv]]",
            "[[download:samples/motors/dim_part.csv|Download dim_part.csv]]",
            "[[download:samples/motors/dim_plant.csv|Download dim_plant.csv]]",
            "[[download:samples/motors/erp_gl_extract.csv|Download erp_gl_extract.csv]]",
            "[[download:samples/motors/erp_gl_extract_2026-03.csv|Download erp_gl_extract_2026-03.csv]]",
            "[[download:samples/motors/erp_gl_extract_2026-03_dropped.csv|Download erp_gl_extract_2026-03_dropped.csv]]",
            "[[download:samples/motors/fact_production.csv|Download fact_production.csv]]",
            "[[download:samples/motors/fact_vehicle_sales.csv|Download fact_vehicle_sales.csv]]",
            "[[download:samples/motors/gen_motors.py|Download gen_motors.py]]",
            "[[download:samples/motors/map_cost_center_plant.csv|Download map_cost_center_plant.csv]]",
            "[[download:samples/motors/motors_recipients.csv|Download motors_recipients.csv]]",
            "[[download:samples/motors/part_purchase.csv|Download part_purchase.csv]]",
            "[[download:samples/motors/std_cost.csv|Download std_cost.csv]]",
        )
        found = re.findall(r"\[\[download:[^\]]+\]\]", page)
        self.assertEqual(tuple(found), labels)
        pack = ROOT / "docs/files/cash13"
        names = sorted(path.name for path in pack.iterdir() if path.is_file())
        self.assertEqual(
            names,
            [
                "01_cash_tables_ddl_load.sql",
                "02_v_cash_flow_week.sql",
                "03_v_cash_13w.sql",
                "04_v_cash_runway.sql",
                "05_v_cash_week1_avf.sql",
                "06_v_receipt_slip.sql",
                "07_checks.sql",
                "README.md",
            ],
        )
        motors = ROOT / "docs/files/samples/motors"
        for folder in (pack, motors):
            for path in folder.iterdir():
                if not path.is_file():
                    continue
                text = path.read_text(encoding="utf-8")
                self.assertNotIn("Siemens", text, path.name)
                self.assertNotRegex(text, r"(?im)^[ \t]*GRANT\b", path.name)
                self.assertNotIn("/workspace/", text, path.name)
        nav = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
        self.assertLess(
            nav.index("snowflake/asof-join.md"),
            nav.index("snowflake/automaker-13-week-cash-runway.md"),
        )

    def test_cost_per_vehicle_links_the_cash_post_and_the_capex_post(self):
        page = (ROOT / "docs/snowflake/automaker-cost-per-vehicle.md").read_text(encoding="utf-8")
        self.assertIn(
            'title: "Cost per vehicle in Snowflake, variance in Jedox"',
            page,
        )
        self.assertIn("social_image: automaker-cost-per-vehicle.png", page)
        self.assertIn(
            '<p class="post-meta">Snowflake + Jedox · Intermediate · ~30 min · Automaker series</p>',
            page,
        )
        self.assertIn('class="docs-note"', page)
        self.assertIn("](automaker-13-week-cash-runway.md)", page)
        self.assertIn("](plan-vs-actuals.md)", page)
        self.assertIn("](../jedox/snowflake-to-jedox.md)", page)
        self.assertIn(
            "**Next in the automaker series:** [tracking capex projects against budget and commitments](automaker-capex-project-tracking.md).",
            page,
        )
        self.assertNotIn("../automaker-13-week-cash-runway/", page)
        self.assertIn("FDH_DEMO.MOTORS", page)
        self.assertIn("FDH Motors", page)
        for figure in (
            "1,914.16",
            "1,959.33",
            "1,236,450.39",
            "1,207,184.99",
            "2,003,815.48",
            "2,078,128.00",
            "−74,312.52",
            "96,130.22",
            "−235,664.00",
            "2,832.70",
            "945.24",
            "2026-03",
        ):
            self.assertIn(figure, page)
        self.assertNotIn("status:", page.lower())
        self.assertNotIn("DRAFT", page)
        self.assertNotIn("Siemens", page)
        self.assertNotIn("/workspace/", page)
        labels = (
            "[[download:samples/motors/fact_production.csv|Download fact_production.csv]]",
            "[[download:samples/motors/fact_vehicle_sales.csv|Download fact_vehicle_sales.csv]]",
            "[[download:samples/motors/map_cost_center_plant.csv|Download map_cost_center_plant.csv]]",
            "[[download:samples/motors/dim_plant.csv|Download dim_plant.csv]]",
            "[[download:samples/motors/dim_model.csv|Download dim_model.csv]]",
            "[[download:samples/motors/dim_market.csv|Download dim_market.csv]]",
            "[[download:samples/fact_actuals.csv|Download fact_actuals.csv]]",
            "[[download:samples/fact_budget.csv|Download fact_budget.csv]]",
            "[[download:samples/dim_account.csv|Download dim_account.csv]]",
            "[[download:samples/motors/load_motors.sql|Download load_motors.sql]]",
            "[[download:samples/load_snowflake.sql|Download load_snowflake.sql]]",
            "[[download:pvm/01_v_plant_cost.sql|Download 01_v_plant_cost.sql]]",
            "[[download:pvm/02_v_cost_per_vehicle.sql|Download 02_v_cost_per_vehicle.sql]]",
            "[[download:pvm/03_v_unit_economics.sql|Download 03_v_unit_economics.sql]]",
            "[[download:pvm/04_v_pvm_variance.sql|Download 04_v_pvm_variance.sql]]",
            "[[download:pvm/05_jedox_rules.txt|Download 05_jedox_rules.txt]]",
            "[[download:pvm/06_checks.sql|Download 06_checks.sql]]",
            "[[download:pvm/README.md|Download README.md]]",
        )
        found = re.findall(r"\[\[download:[^\]]+\]\]", page)
        self.assertEqual(tuple(found), labels)
        pack = ROOT / "docs/files/pvm"
        names = sorted(path.name for path in pack.iterdir() if path.is_file())
        self.assertEqual(
            names,
            [
                "01_v_plant_cost.sql",
                "02_v_cost_per_vehicle.sql",
                "03_v_unit_economics.sql",
                "04_v_pvm_variance.sql",
                "05_jedox_rules.txt",
                "06_checks.sql",
                "README.md",
            ],
        )
        for path in pack.iterdir():
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("Siemens", text, path.name)
            self.assertNotRegex(text, r"(?im)^[ \t]*GRANT\b", path.name)
            self.assertNotIn("/workspace/", text, path.name)
        nav = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
        self.assertLess(
            nav.index("snowflake/automaker-13-week-cash-runway.md"),
            nav.index("snowflake/automaker-cost-per-vehicle.md"),
        )

    def test_capex_project_tracking_keeps_fictional_totals_and_marks_the_diagram(self):
        page = (ROOT / "docs/snowflake/automaker-capex-project-tracking.md").read_text(encoding="utf-8")
        self.assertIn(
            'title: "Capex tracking: budget vs committed vs actual"',
            page,
        )
        self.assertIn("social_image: automaker-capex-project-tracking.png", page)
        self.assertIn(
            '<p class="post-meta">Snowflake · Intermediate · ~25 min · Automaker series</p>',
            page,
        )
        self.assertIn('class="docs-note"', page)
        self.assertIn("](automaker-13-week-cash-runway.md)", page)
        self.assertEqual(page.count("](../jedox/failure-alerts.md)"), 2)
        self.assertIn("Swipe to see the full diagram", page)
        self.assertIn('src="../capex-flow.svg"', page)
        self.assertIn(
            "Capex flow for FDH Motors: request (CAPEX_PROJECT), approve, commit "
            "(open POs in CAPEX_COMMIT), invoice (CAPEX_ACTUAL), check "
            "(V_CAPEX_STATUS, V_CAPEX_EXCEPTIONS: 2 over budget, 1 unapproved spend, "
            "1 approver = owner), then alert (V_CAPEX_ALERT, 8 rows). If there are "
            "no exceptions, nothing is sent.",
            page,
        )
        self.assertNotIn("TODO", page)
        self.assertNotIn("diagrams/capex-flow.svg", page)
        self.assertTrue((ROOT / "docs/snowflake/capex-flow.svg").is_file())
        self.assertIn(
            "**Next in the automaker series:** [rolling up BOM cost and purchase price variance](automaker-bom-cost-rollup.md).",
            page,
        )
        self.assertIn("FDH_DEMO.MOTORS", page)
        self.assertIn("FDH Motors", page)
        for figure in (
            "7,400,000.00",
            "1,202,500.00",
            "5,320,500.00",
            "877,000.00",
            "PRJ03",
            "PRJ05",
            "PRJ09",
            "PRJ10",
            "PRJ07",
            "PRJ11",
            "112.00%",
            "8",
        ):
            self.assertIn(figure, page)
        self.assertNotIn("status:", page.lower())
        self.assertNotIn("DRAFT", page)
        self.assertNotIn("Siemens", page)
        self.assertNotIn("/workspace/", page)
        labels = (
            "[[download:samples/motors/capex_project.csv|Download capex_project.csv]]",
            "[[download:samples/motors/capex_commit.csv|Download capex_commit.csv]]",
            "[[download:samples/motors/capex_actual.csv|Download capex_actual.csv]]",
            "[[download:samples/motors/motors_recipients.csv|Download motors_recipients.csv]]",
            "[[download:samples/motors/load_motors.sql|Download load_motors.sql]]",
            "[[download:capex/01_v_capex_status.sql|Download 01_v_capex_status.sql]]",
            "[[download:capex/02_v_capex_exceptions.sql|Download 02_v_capex_exceptions.sql]]",
            "[[download:capex/03_v_capex_alert.sql|Download 03_v_capex_alert.sql]]",
            "[[download:capex/04_checks.sql|Download 04_checks.sql]]",
            "[[download:capex/README.md|Download README.md]]",
        )
        found = re.findall(r"\[\[download:[^\]]+\]\]", page)
        self.assertEqual(tuple(found), labels)
        pack = ROOT / "docs/files/capex"
        names = sorted(path.name for path in pack.iterdir() if path.is_file())
        self.assertEqual(
            names,
            [
                "01_v_capex_status.sql",
                "02_v_capex_exceptions.sql",
                "03_v_capex_alert.sql",
                "04_checks.sql",
                "README.md",
            ],
        )
        for path in pack.iterdir():
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("Siemens", text, path.name)
            self.assertNotRegex(text, r"(?im)^[ \t]*GRANT\b", path.name)
            self.assertNotIn("/workspace/", text, path.name)
        nav = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
        self.assertLess(
            nav.index("snowflake/automaker-cost-per-vehicle.md"),
            nav.index("snowflake/automaker-capex-project-tracking.md"),
        )

    def test_bom_cost_rollup_keeps_fictional_totals_and_stays_free(self):
        page = (ROOT / "docs/snowflake/automaker-bom-cost-rollup.md").read_text(encoding="utf-8")
        self.assertIn(
            'title: "BOM cost rollup and PPV in Snowflake"',
            page,
        )
        self.assertIn("social_image: automaker-bom-cost-rollup.png", page)
        self.assertIn(
            '<p class="post-meta">Snowflake · Intermediate · ~30 min · Automaker series</p>',
            page,
        )
        self.assertIn('class="docs-note"', page)
        self.assertIn("](automaker-cost-per-vehicle.md)", page)
        self.assertIn("](month-end-snapshots.md)", page)
        self.assertIn("Swipe to see the full diagram", page)
        self.assertIn('src="../bom-tree.svg"', page)
        self.assertIn(
            "Bill of materials for model M-B: the vehicle is built from four assemblies "
            "(A-BODY-B, A-PT-B, A-INT-B and the shared A-ELEC), which together hold 14 part lines.",
            page,
        )
        self.assertNotIn("diagrams/bom-tree.svg", page)
        self.assertIn(
            "**Next in the automaker series:** [ERP-to-warehouse load controls](automaker-erp-control-totals.md).",
            page,
        )
        self.assertNotIn("paid template", page.lower())
        self.assertNotIn("template", page.lower())
        self.assertNotRegex(page, r"\]\([^)]*(?:paid|template)")
        self.assertIn("FDH_DEMO.MOTORS", page)
        self.assertIn("FDH Motors", page)
        for figure in (
            "8,310.10",
            "11,707.40",
            "11,323.40",
            "46,159.51",
            "42,000.00",
            "81,940.27",
            "3,864.00",
            "P-TRIM-B",
            "P-ECU-01",
            "P-PANEL-B",
            "P-CELL-01",
            "2026-03",
            "2026-05",
        ):
            self.assertIn(figure, page)
        self.assertNotIn("status:", page.lower())
        self.assertNotIn("DRAFT", page)
        self.assertNotIn("Siemens", page)
        self.assertNotIn("/workspace/", page)
        labels = (
            "[[download:samples/motors/dim_part.csv|Download dim_part.csv]]",
            "[[download:samples/motors/bom.csv|Download bom.csv]]",
            "[[download:samples/motors/std_cost.csv|Download std_cost.csv]]",
            "[[download:samples/motors/part_purchase.csv|Download part_purchase.csv]]",
            "[[download:samples/motors/fact_production.csv|Download fact_production.csv]]",
            "[[download:samples/motors/load_motors.sql|Download load_motors.sql]]",
            "[[download:bom/01_v_bom_exploded.sql|Download 01_v_bom_exploded.sql]]",
            "[[download:bom/02_v_std_cost_rollup.sql|Download 02_v_std_cost_rollup.sql]]",
            "[[download:bom/03_v_ppv.sql|Download 03_v_ppv.sql]]",
            "[[download:bom/04_v_usage_var.sql|Download 04_v_usage_var.sql]]",
            "[[download:bom/05_checks.sql|Download 05_checks.sql]]",
            "[[download:bom/README.md|Download README.md]]",
        )
        found = re.findall(r"\[\[download:[^\]]+\]\]", page)
        self.assertEqual(tuple(found), labels)
        pack = ROOT / "docs/files/bom"
        names = sorted(path.name for path in pack.iterdir() if path.is_file())
        self.assertEqual(
            names,
            [
                "01_v_bom_exploded.sql",
                "02_v_std_cost_rollup.sql",
                "03_v_ppv.sql",
                "04_v_usage_var.sql",
                "05_checks.sql",
                "README.md",
            ],
        )
        for path in pack.iterdir():
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("Siemens", text, path.name)
            self.assertNotRegex(text, r"(?im)^[ \t]*GRANT\b", path.name)
            self.assertNotIn("/workspace/", text, path.name)
            self.assertNotIn("template", text.lower(), path.name)
        self.assertTrue((ROOT / "docs/snowflake/bom-tree.svg").is_file())
        nav = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
        self.assertLess(
            nav.index("snowflake/automaker-capex-project-tracking.md"),
            nav.index("snowflake/automaker-bom-cost-rollup.md"),
        )

    def test_erp_control_totals_keeps_fictional_totals_and_stays_free(self):
        page = (ROOT / "docs/snowflake/automaker-erp-control-totals.md").read_text(encoding="utf-8")
        self.assertIn(
            'title: "ERP to Snowflake to Jedox control totals"',
            page,
        )
        self.assertIn("social_image: automaker-erp-control-totals.png", page)
        self.assertIn(
            '<p class="post-meta">Snowflake + Jedox · Intermediate · ~35 min · Automaker series</p>',
            page,
        )
        self.assertIn('class="docs-note"', page)
        self.assertEqual(page.count("](../jedox/snowflake-to-jedox.md)"), 2)
        self.assertEqual(page.count("](../jedox/failure-alerts.md)"), 2)
        self.assertIn("Swipe to see the full diagram", page)
        self.assertIn('src="../control-totals.svg"', page)
        self.assertIn(
            "R2 FAIL, because one line was dropped (−6,035.36), so the Jedox load is blocked and step 3 shows MISSING_HOP; R3 DUPLICATE.",
            page,
        )
        self.assertIn("CREATE TABLE IF NOT EXISTS ERP_GL_LANDING", page)
        self.assertIn(
            "should be INSERT and SELECT only (no UPDATE, DELETE or ownership)",
            page,
        )
        self.assertNotIn("INSERT-only", page)
        self.assertIn(
            "Only accept file names that match a pattern such as ^erp_gl_extract_[0-9]{4}-[0-9]{2}[a-z_]*\\.csv\\.gz$ before you build the string.",
            page,
        )
        self.assertIn("is only a template for that row", page)
        self.assertIn(
            "**Next in the automaker series:** [close automation and anomaly detection](automaker-close-tracker-anomaly-flags.md).",
            page,
        )
        self.assertNotIn("paid template", page.lower())
        self.assertNotRegex(page, r"\]\([^)]*(?:paid|template)")
        self.assertIn("FDH_DEMO.MOTORS", page)
        self.assertIn("FDH Motors", page)
        for figure in (
            "284",
            "58",
            "1,466,143.86",
            "1,460,108.50",
            "−6,035.36",
            "6,035.36",
            "FDH1-202603-CC4000-600000",
        ):
            self.assertIn(figure, page)
        self.assertNotIn("status:", page.lower())
        self.assertNotIn("DRAFT", page)
        self.assertNotIn("Siemens", page)
        self.assertNotIn("/workspace/", page)
        labels = (
            "[[download:samples/motors/erp_gl_extract_2026-03.csv|Download erp_gl_extract_2026-03.csv]]",
            "[[download:samples/motors/erp_gl_extract_2026-03_dropped.csv|Download erp_gl_extract_2026-03_dropped.csv]]",
            "[[download:samples/motors/load_motors.sql|Download load_motors.sql]]",
            "[[download:erpctl/01_erp_gl_landing_ddl.sql|Download 01_erp_gl_landing_ddl.sql]]",
            "[[download:erpctl/02_views.sql|Download 02_views.sql]]",
            "[[download:erpctl/03_load_and_log.sql|Download 03_load_and_log.sql]]",
            "[[download:erpctl/04_v_control_recon.sql|Download 04_v_control_recon.sql]]",
            "[[download:erpctl/05_jedox_hop.sql|Download 05_jedox_hop.sql]]",
            "[[download:erpctl/06_control_evidence.sql|Download 06_control_evidence.sql]]",
            "[[download:erpctl/07_checks.sql|Download 07_checks.sql]]",
            "[[download:erpctl/README.md|Download README.md]]",
        )
        found = re.findall(r"\[\[download:[^\]]+\]\]", page)
        self.assertEqual(tuple(found), labels)
        pack = ROOT / "docs/files/erpctl"
        names = sorted(path.name for path in pack.iterdir() if path.is_file())
        self.assertEqual(
            names,
            [
                "01_erp_gl_landing_ddl.sql",
                "02_views.sql",
                "03_load_and_log.sql",
                "04_v_control_recon.sql",
                "05_jedox_hop.sql",
                "06_control_evidence.sql",
                "07_checks.sql",
                "README.md",
            ],
        )
        ddl = (pack / "01_erp_gl_landing_ddl.sql").read_text(encoding="utf-8")
        self.assertIn("USE SCHEMA FDH_DEMO.MOTORS;", ddl)
        self.assertIn("CREATE TABLE IF NOT EXISTS ERP_GL_LANDING", ddl)
        log = (pack / "03_load_and_log.sql").read_text(encoding="utf-8")
        self.assertIn("INSERT INTO LOAD_LOG", log)
        self.assertIn(
            "Only accept file names that match a pattern such as ^erp_gl_extract_[0-9]{4}-[0-9]{2}[a-z_]*\\.csv\\.gz$ before you build the string.",
            log,
        )
        evidence = (pack / "06_control_evidence.sql").read_text(encoding="utf-8")
        self.assertIn("INSERT INTO CONTROL_EVIDENCE", evidence)
        for path in pack.iterdir():
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("Siemens", text, path.name)
            self.assertNotRegex(text, r"(?im)^[ \t]*GRANT\b", path.name)
            self.assertNotRegex(text, r"(?im)^[ \t]*(?:UPDATE|DELETE|MERGE|TRUNCATE)\b", path.name)
            self.assertNotIn("/workspace/", text, path.name)
            self.assertNotIn("paid template", text.lower(), path.name)
            if path.suffix == ".sql" and path.name != "05_jedox_hop.sql":
                self.assertIn("USE SCHEMA FDH_DEMO.MOTORS;", text, path.name)
            if path.name == "05_jedox_hop.sql":
                self.assertNotRegex(
                    text,
                    r"(?im)^[ \t]*(?:CREATE|INSERT|COPY|GRANT)\b",
                    path.name,
                )
        self.assertTrue((ROOT / "docs/snowflake/control-totals.svg").is_file())
        nav = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
        self.assertLess(
            nav.index("snowflake/automaker-bom-cost-rollup.md"),
            nav.index("snowflake/automaker-erp-control-totals.md"),
        )

    def test_close_tracker_anomaly_flags_stay_free_and_read_only(self):
        page = (ROOT / "docs/snowflake/automaker-close-tracker-anomaly-flags.md").read_text(encoding="utf-8")
        self.assertIn(
            'title: "Close tracking and journal anomaly flags in SQL"',
            page,
        )
        self.assertIn("social_image: automaker-close-tracker-anomaly-flags.png", page)
        self.assertIn(
            '<p class="post-meta">Snowflake · Intermediate · ~30 min · Automaker series</p>',
            page,
        )
        self.assertIn('class="docs-note"', page)
        self.assertIn("](automaker-erp-control-totals.md)", page)
        self.assertEqual(page.count("](../jedox/failure-alerts.md)"), 2)
        self.assertIn("Swipe to see the full diagram", page)
        self.assertIn('src="../close-anomaly.svg"', page)
        self.assertIn("eight views and nothing else", page)
        self.assertIn("gl.accountant@example.com", page)
        self.assertIn("**That's the automaker series.** Start again from the [Snowflake notes](index.md).", page)
        self.assertNotIn("automaker-13-week-cash-runway", page)
        self.assertNotIn("paid", page.lower())
        self.assertNotIn("template", page.lower())
        self.assertNotIn("status:", page.lower())
        self.assertNotIn("DRAFT", page)
        self.assertNotIn("Siemens", page)
        self.assertNotIn("/workspace/", page)
        for figure in ("1,602", "25", "35", "39", "33", "−1,840.25", "−5.06", "n−1"):
            self.assertIn(figure, page)
        labels = (
            "[[download:samples/motors/close_task.csv|Download close_task.csv]]",
            "[[download:samples/motors/erp_gl_extract.csv|Download erp_gl_extract.csv]]",
            "[[download:samples/motors/motors_recipients.csv|Download motors_recipients.csv]]",
            "[[download:samples/motors/load_motors.sql|Download load_motors.sql]]",
            "[[download:samples/dim_account.csv|Download dim_account.csv]]",
            "[[download:anomaly/01_v_close_status.sql|Download 01_v_close_status.sql]]",
            "[[download:anomaly/02_v_je_zscore.sql|Download 02_v_je_zscore.sql]]",
            "[[download:anomaly/03_v_je_iqr.sql|Download 03_v_je_iqr.sql]]",
            "[[download:anomaly/04_v_je_rules.sql|Download 04_v_je_rules.sql]]",
            "[[download:anomaly/05_v_je_flags_alert.sql|Download 05_v_je_flags_alert.sql]]",
            "[[download:anomaly/06_checks.sql|Download 06_checks.sql]]",
            "[[download:anomaly/README.md|Download README.md]]",
        )
        found = re.findall(r"\[\[download:[^\]]+\]\]", page)
        self.assertEqual(tuple(found), labels)
        pack = ROOT / "docs/files/anomaly"
        names = sorted(path.name for path in pack.iterdir() if path.is_file())
        self.assertEqual(
            names,
            [
                "01_v_close_status.sql",
                "02_v_je_zscore.sql",
                "03_v_je_iqr.sql",
                "04_v_je_rules.sql",
                "05_v_je_flags_alert.sql",
                "06_checks.sql",
                "README.md",
            ],
        )
        for path in pack.iterdir():
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("Siemens", text, path.name)
            self.assertNotRegex(text, r"(?im)^[ \t]*GRANT\b", path.name)
            self.assertNotRegex(text, r"(?im)^[ \t]*(?:INSERT|UPDATE|DELETE|MERGE|TRUNCATE|COPY)\b", path.name)
            self.assertNotIn("/workspace/", text, path.name)
            self.assertNotIn("paid", text.lower(), path.name)
            if path.suffix == ".sql":
                self.assertIn("USE SCHEMA FDH_DEMO.MOTORS;", text, path.name)
                self.assertNotRegex(text, r"(?im)^[ \t]*CREATE TABLE\b", path.name)
        recipients = (ROOT / "docs/files/samples/motors/motors_recipients.csv").read_text(encoding="utf-8")
        self.assertIn("GL_ACCOUNTANT,gl.accountant@example.com,Gl Accountant (Example)", recipients)
        generator = (ROOT / "docs/files/samples/motors/gen_motors.py").read_text(encoding="utf-8")
        self.assertIn('{"CAPEX_COMMITTEE", "GL_ACCOUNTANT"}', generator)
        self.assertTrue((ROOT / "docs/snowflake/close-anomaly.svg").is_file())
        nav = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
        self.assertLess(
            nav.index("snowflake/automaker-erp-control-totals.md"),
            nav.index("snowflake/automaker-close-tracker-anomaly-flags.md"),
        )

    def test_planning_tool_load_file_keeps_check_figures_and_verified_vendor_docs(self):
        page = (ROOT / "docs/snowflake/planning-tool-load-file.md").read_text(encoding="utf-8")
        self.assertIn(
            'title: "A planning-tool load file from Snowflake that ties before you send it"',
            page,
        )
        self.assertIn("social_image: planning-tool-load-file.png", page)
        self.assertIn('<p class="post-meta">Snowflake · Intermediate · ~25 min</p>', page)
        self.assertIn('class="docs-note"', page)
        self.assertIn("](finance-sql-snowflake.md)", page)
        self.assertIn("Swipe to see the full diagram", page)
        self.assertIn('src="../plan-export-pipeline.svg"', page)
        self.assertIn(
            "https://help.anaplan.com/set-up-a-data-import-into-modules-8d55fc47-e743-4630-b619-2481fa8645ae",
            page,
        )
        self.assertIn("https://kb.pigment.com/docs/import-manually-lists", page)
        self.assertNotIn("Adaptive Planning", page)
        self.assertNotIn("TBD", page)
        self.assertNotIn("status:", page.lower())
        self.assertNotIn("DRAFT", page)
        self.assertNotIn("Siemens", page)
        self.assertNotIn("/workspace/", page)
        for figure in (
            "58",
            "696",
            "754",
            "1,466,143.86",
            "17,253,220.89",
            "−37,289.23",
            "1,428,854.63",
            "−1",
        ):
            self.assertIn(figure, page)
        self.assertIn("[`fact_actuals.csv`](../files/samples/fact_actuals.csv)", page)
        self.assertIn("[`fact_budget.csv`](../files/samples/fact_budget.csv)", page)
        labels = (
            "[[download:planexport/01_v_plan_export_long.sql|Download 01_v_plan_export_long.sql]]",
            "[[download:planexport/02_copy_into_export.sql|Download 02_copy_into_export.sql]]",
            "[[download:planexport/03_reimport_and_recon.sql|Download 03_reimport_and_recon.sql]]",
            "[[download:planexport/04_broken_file_demo.sql|Download 04_broken_file_demo.sql]]",
            "[[download:planexport/05_wide_variant.sql|Download 05_wide_variant.sql]]",
            "[[download:planexport/README.md|Download README.md]]",
        )
        found = re.findall(r"\[\[download:[^\]]+\]\]", page)
        self.assertEqual(tuple(found), labels)
        pack = ROOT / "docs/files/planexport"
        names = sorted(path.name for path in pack.iterdir() if path.is_file())
        self.assertEqual(
            names,
            [
                "01_v_plan_export_long.sql",
                "02_copy_into_export.sql",
                "03_reimport_and_recon.sql",
                "04_broken_file_demo.sql",
                "05_wide_variant.sql",
                "README.md",
            ],
        )
        for path in pack.iterdir():
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("Siemens", text, path.name)
            self.assertNotRegex(text, r"(?im)^[ \t]*GRANT\b", path.name)
            self.assertNotIn("/workspace/", text, path.name)
            self.assertIn("FDH_DEMO", text, path.name)
            if path.suffix == ".sql":
                self.assertIn("USE SCHEMA FDH_DEMO.SAMPLE;", text, path.name)
        long_sql = (pack / "01_v_plan_export_long.sql").read_text(encoding="utf-8")
        self.assertIn("CREATE OR REPLACE VIEW V_PLAN_EXPORT_LONG", long_sql)
        copy_sql = (pack / "02_copy_into_export.sql").read_text(encoding="utf-8")
        self.assertIn("COPY INTO @SAMPLE_STAGE/plan_export/plan_load_2026_03.csv", copy_sql)
        self.assertIn("Actual 58 / 1466143.86", copy_sql)
        self.assertIn("Budget 696 / 17253220.89", copy_sql)
        recon = (pack / "03_reimport_and_recon.sql").read_text(encoding="utf-8")
        self.assertIn("CREATE OR REPLACE VIEW V_PLAN_EXPORT_RECON", recon)
        self.assertIn("1466143.86", recon)
        self.assertIn("17253220.89", recon)
        broken = (pack / "04_broken_file_demo.sql").read_text(encoding="utf-8")
        self.assertIn("DELETE FROM PLAN_EXPORT_REIMPORT", broken)
        self.assertIn("-37289.23", broken)
        self.assertIn("/ -1", broken)
        wide = (pack / "05_wide_variant.sql").read_text(encoding="utf-8")
        self.assertIn("AS m2025_10", wide)
        self.assertIn("AS m2026_09", wide)
        self.assertIn("Expect 58 rows", wide)
        self.assertTrue((ROOT / "docs/snowflake/plan-export-pipeline.svg").is_file())
        self.assertTrue((ROOT / "docs/assets/social/planning-tool-load-file.png").is_file())
        nav = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
        self.assertLess(
            nav.index("snowflake/finance-sql-snowflake.md"),
            nav.index("snowflake/planning-tool-load-file.md"),
        )
        self.assertLess(
            nav.index("snowflake/planning-tool-load-file.md"),
            nav.index("snowflake/automaker-13-week-cash-runway.md"),
        )





if __name__ == "__main__":
    unittest.main()


class CleanupGuardTests(unittest.TestCase):
    """Guards from the 2026-10-26 review cleanup."""

    def test_bas_files_use_crlf(self):
        for path in (ROOT / "docs" / "files").rglob("*.bas"):
            data = path.read_bytes()
            self.assertIn(b"\r\n", data, path)
            self.assertEqual(data.count(b"\n"), data.count(b"\r\n"), path)

    def test_no_internal_reviewer_names_in_published_files(self):
        names = re.compile(
            r"\b(Flake|J-dox|Website QA|Picky Reader|Security Guard|Sample Data Steward|VBA Pro|Web Designer|Site Maintainer|Content Writer)\b"
        )
        for path in (ROOT / "docs").rglob("*"):
            if not path.is_file() or path.suffix not in {".md", ".js", ".json", ".html", ".sql", ".bas", ".groovy", ".csv"}:
                continue
            if "codemirror" in path.name:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            self.assertIsNone(names.search(text), path)

    def test_worker_setup_is_not_published(self):
        self.assertFalse((ROOT / "docs" / "WORKER-SETUP.md").exists())
        self.assertNotIn("WORKER-SETUP", (ROOT / "mkdocs.yml").read_text(encoding="utf-8"))
        self.assertTrue((ROOT / "worker" / "SETUP.md").is_file())


class KeyPairMigrationTests(unittest.TestCase):
    """Post 06: move JEDOX_SVC from a password to a key pair."""

    def test_key_pair_migration_keeps_reviewed_steps_and_placeholder_key(self):
        page = (ROOT / "docs/snowflake/key-pair-migration.md").read_text(encoding="utf-8")
        self.assertIn(
            'title: "Move your Jedox Snowflake connection from password to key pair"',
            page,
        )
        self.assertIn("social_image: key-pair-migration.png", page)
        self.assertIn(
            '<p class="post-meta">Snowflake · Intermediate · ~20 min</p>',
            page,
        )
        self.assertIn('class="docs-note"', page)
        self.assertIn("Swipe to see the full diagram", page)
        self.assertIn('src="../06-keypair-diagram.svg"', page)
        self.assertIn("](../jedox/snowflake-to-jedox.md)", page)
        self.assertIn(
            "](../jedox/snowflake-to-jedox.md#1-create-a-service-user-for-jedox)",
            page,
        )
        self.assertNotIn("snowflake-to-jedox.md#2-a-service-user", page)
        for figure in ("58", "1,466,143.86", "JEDOX_SVC", "EXCEL_ODBC_SVC", "FDH_DEMO"):
            self.assertIn(figure, page)
        self.assertIn("MIIB...REPLACE_ME", page)
        self.assertNotIn("status:", page.lower())
        self.assertNotIn("DRAFT", page)
        self.assertNotIn("Siemens", page)
        self.assertNotIn("/workspace/", page)
        self.assertNotIn("-----BEGIN", page)
        self.assertNotIn("BEGIN PRIVATE", page)
        labels = (
            "[[download:keypair/find_affected_users.sql|Download find_affected_users.sql]]",
            "[[download:keypair/migrate_jedox_svc.sql|Download migrate_jedox_svc.sql]]",
            "[[download:keypair/verify_keypair_logins.sql|Download verify_keypair_logins.sql]]",
        )
        found = re.findall(r"\[\[download:[^\]]+\]\]", page)
        self.assertEqual(tuple(found), labels)
        pack = ROOT / "docs/files/keypair"
        names = sorted(path.name for path in pack.iterdir() if path.is_file())
        self.assertEqual(
            names,
            [
                "find_affected_users.sql",
                "migrate_jedox_svc.sql",
                "verify_keypair_logins.sql",
            ],
        )
        for path in pack.iterdir():
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("Siemens", text, path.name)
            self.assertNotIn("/workspace/", text, path.name)
            self.assertNotIn("-----BEGIN", text, path.name)
            self.assertNotRegex(text, r"(?im)^[ \t]*GRANT\b", path.name)
            self.assertNotRegex(text, r"-----BEGIN [A-Z ]*PRIVATE KEY-----", path.name)
        migrate = (pack / "migrate_jedox_svc.sql").read_text(encoding="utf-8")
        self.assertIn("ALTER USER JEDOX_SVC SET RSA_PUBLIC_KEY = 'MIIB...REPLACE_ME';", migrate)
        self.assertIn("ALTER USER JEDOX_SVC SET PASSWORD = NULL;", migrate)
        self.assertIn("ALTER USER JEDOX_SVC SET TYPE = SERVICE;", migrate)
        verify = (pack / "verify_keypair_logins.sql").read_text(encoding="utf-8")
        self.assertIn("FDH_DEMO.INFORMATION_SCHEMA.LOGIN_HISTORY_BY_USER", verify)
        find = (pack / "find_affected_users.sql").read_text(encoding="utf-8")
        self.assertIn("SHOW USERS;", find)
        self.assertIn("LEGACY_SERVICE", find)
        self.assertTrue((ROOT / "docs/snowflake/06-keypair-diagram.svg").is_file())
        self.assertTrue((ROOT / "docs/snowflake/06-keypair-diagram.png").is_file())
        social = ROOT / "docs/assets/social/key-pair-migration.png"
        png = social.read_bytes()
        self.assertTrue(png.startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertEqual(int.from_bytes(png[16:20], "big"), 1200)
        self.assertEqual(int.from_bytes(png[20:24], "big"), 630)
        gitignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
        self.assertIn("*.p8", gitignore)
        self.assertIn("*.pem", gitignore)
        nav = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
        self.assertLess(
            nav.index("snowflake/automaker-close-tracker-anomaly-flags.md"),
            nav.index("snowflake/key-pair-migration.md"),
        )


class ClearCubeSliceTests(unittest.TestCase):
    """Jedox 04: clear one MOTORS_COST slice with Clear selection."""

    def test_clear_cube_slice_keeps_the_reviewed_wording(self):
        page = (ROOT / "docs/jedox/clear-a-cube-slice-safely.md").read_text(encoding="utf-8")
        self.assertIn('title: "Clear one cube slice safely in Modeler"', page)
        self.assertIn("social_image: clear-a-cube-slice-safely.png", page)
        self.assertIn("home_tag: Modeler", page)
        self.assertIn(
            '<p class="post-meta">Jedox · Intermediate · ~10 min</p>',
            page,
        )
        self.assertIn('class="docs-note"', page)
        self.assertIn("Checked against the official docs · not yet run on a live system", page)
        self.assertIn("Swipe to see the full diagram", page)
        self.assertIn('src="../clear-all-vs-clear-selection.svg"', page)
        self.assertIn("Clear all shows every cell empty", page)
        self.assertIn('src="../clear-a-cube-slice-safely.png"', page)
        self.assertIn("](snowflake-to-jedox.md)", page)
        self.assertNotIn("github.com", page)
        self.assertNotIn("behaviour", page)
        self.assertNotIn("—", page)
        self.assertNotIn("–", page)
        self.assertNotIn("DRAFT", page)
        self.assertNotIn("Siemens", page)
        for figure in ("MOTORS_COST", "P100", "P200", "P300", "2026-03", "1,236,450.39", "FDH Motors"):
            self.assertIn(figure, page)
        self.assertEqual(page.count("behavior"), 3)
        social = ROOT / "docs/assets/social/clear-a-cube-slice-safely.png"
        png = social.read_bytes()
        self.assertTrue(png.startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertEqual(int.from_bytes(png[16:20], "big"), 1200)
        self.assertEqual(int.from_bytes(png[20:24], "big"), 630)
        self.assertTrue((ROOT / "docs/jedox/clear-all-vs-clear-selection.svg").is_file())
        self.assertTrue((ROOT / "docs/jedox/clear-all-vs-clear-selection.png").is_file())
        self.assertTrue((ROOT / "docs/jedox/clear-a-cube-slice-safely.svg").is_file())
        self.assertTrue((ROOT / "docs/jedox/clear-a-cube-slice-safely.webp").is_file())
        nav = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
        self.assertLess(
            nav.index("jedox/automated-value-emails.md"),
            nav.index("jedox/clear-a-cube-slice-safely.md"),
        )
        self.assertLess(
            nav.index("jedox/clear-a-cube-slice-safely.md"),
            nav.index("jedox/email-builder.md"),
        )
        index = (ROOT / "docs/jedox/index.md").read_text(encoding="utf-8")
        self.assertIn('href="clear-a-cube-slice-safely/"', index)
        summary = (
            "Since Jedox 2026.1, use Clear selection to clear one slice, "
            "because Clear all ignores element rights and empties the whole cube."
        )
        self.assertIn(summary, index)
        self.assertIn(summary, (ROOT / "card-summaries.md").read_text(encoding="utf-8"))


class LocaleSafeConversionTests(unittest.TestCase):
    """VBA 07: convert amounts and dates by the file's locale, not the machine."""

    def test_locale_safe_conversion_keeps_reviewed_figures_and_site_downloads(self):
        page = (ROOT / "docs/vba/locale-safe-conversion.md").read_text(encoding="utf-8")
        self.assertIn(
            'title: "Locale-safe amounts and dates in Excel VBA, without Val"',
            page,
        )
        self.assertIn("social_image: locale-safe-conversion.png", page)
        self.assertIn(
            '<p class="post-meta">VBA · Excel · Intermediate · ~25 min</p>',
            page,
        )
        self.assertIn('class="docs-note"', page)
        self.assertIn(
            "The macros were checked statically and against the demo data.",
            page,
        )
        self.assertIn(
            "They have not yet been run live in Windows Excel under US and German regional settings.",
            page,
        )
        self.assertNotIn("pending before merge", page.lower())
        self.assertIn("Swipe to see the full diagram", page)
        self.assertIn('src="../locale-safe-conversion-flow.svg"', page)
        self.assertIn("](../snowflake/automaker-erp-control-totals.md)", page)
        self.assertIn("](month-close-checks.md)", page)
        self.assertNotIn("github.com", page)
        self.assertNotIn("—", page)
        self.assertNotIn("DRAFT", page)
        self.assertNotIn("Siemens", page)
        self.assertNotIn("/workspace/", page)
        for figure in (
            "1,466,143.86",
            "1.466.143,86",
            "1,430,954.37",
            "6,035.36",
            "284",
            "36",
            "0.00",
            "FDH Motors",
            "1466143.8599999992",
        ):
            self.assertIn(figure, page)
        labels = (
            "[[download:vba07/FDH_LocaleConvert.bas|Download FDH_LocaleConvert.bas]]",
            "[[download:vba07/FDH_LocaleDemo.bas|Download FDH_LocaleDemo.bas]]",
            "[[download:vba07/locale_fixture.csv|Download locale_fixture.csv]]",
            "[[download:vba07/erp_extract_2026-03_us.csv|Download erp_extract_2026-03_us.csv]]",
            "[[download:vba07/erp_extract_2026-03_de.csv|Download erp_extract_2026-03_de.csv]]",
            "[[download:vba07/README.md|Download README.md]]",
        )
        found = re.findall(r"\[\[download:[^\]]+\]\]", page)
        self.assertEqual(tuple(found), labels)
        pack = ROOT / "docs/files/vba07"
        names = sorted(path.name for path in pack.iterdir() if path.is_file())
        self.assertEqual(
            names,
            [
                "FDH_LocaleConvert.bas",
                "FDH_LocaleDemo.bas",
                "README.md",
                "erp_extract_2026-03_de.csv",
                "erp_extract_2026-03_us.csv",
                "locale_fixture.csv",
            ],
        )
        for path in pack.iterdir():
            if path.suffix == ".bas":
                data = path.read_bytes()
                self.assertIn(b"\r\n", data, path.name)
                self.assertEqual(data.count(b"\n"), data.count(b"\r\n"), path.name)
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("Siemens", text, path.name)
            self.assertNotIn("/workspace/", text, path.name)
            self.assertNotIn("github.com", text, path.name)
        convert = (pack / "FDH_LocaleConvert.bas").read_text(encoding="utf-8")
        self.assertIn('Attribute VB_Name = "FDH_LocaleConvert"', convert)
        self.assertIn("Public Function TryParseAmount", convert)
        self.assertIn("Public Function TryParseDate", convert)
        demo = (pack / "FDH_LocaleDemo.bas").read_text(encoding="utf-8")
        self.assertIn("Public Sub RunLocaleCheck()", demo)
        self.assertIn("Public Sub RunExtractTieOut()", demo)
        us = (pack / "erp_extract_2026-03_us.csv").read_text(encoding="utf-8")
        de = (pack / "erp_extract_2026-03_de.csv").read_text(encoding="utf-8")
        self.assertIn("TRAILER;284;;1,466,143.86", us)
        self.assertIn("TRAILER;284;;1.466.143,86", de)
        self.assertEqual(us.count("\n"), 286)
        self.assertEqual(de.count("\n"), 286)
        fixture = (pack / "locale_fixture.csv").read_text(encoding="utf-8")
        self.assertEqual(fixture.count("\n"), 37)
        self.assertTrue((ROOT / "docs/vba/locale-safe-conversion-flow.svg").is_file())
        social = ROOT / "docs/assets/social/locale-safe-conversion.png"
        png = social.read_bytes()
        self.assertTrue(png.startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertEqual(int.from_bytes(png[16:20], "big"), 1200)
        self.assertEqual(int.from_bytes(png[20:24], "big"), 630)
        nav = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
        self.assertLess(
            nav.index("vba/excel-thin-front-end.md"),
            nav.index("vba/locale-safe-conversion.md"),
        )
        index = (ROOT / "docs/vba/index.md").read_text(encoding="utf-8")
        self.assertIn('href="locale-safe-conversion/"', index)
        summary = (
            "Convert German and US amount and date text with the file's separators, "
            "then tie both March extracts to 284 lines and 1,466,143.86."
        )
        self.assertIn(summary, index)
        self.assertIn(summary, (ROOT / "card-summaries.md").read_text(encoding="utf-8"))
