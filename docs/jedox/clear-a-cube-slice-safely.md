---
date: 2026-11-30
title: "Clear one cube slice safely in Modeler"
description: "Since Jedox 2026.1, Clear all ignores element rights and empties the whole cube. Use Clear selection to clear one slice safely."
social_image: clear-a-cube-slice-safely.png
home_tag: Modeler
---

# Clear one cube slice safely in Modeler: use Clear selection, not Clear all

<p class="post-meta">Jedox · Intermediate · ~10 min</p>

<aside class="docs-note" role="note">
  <p class="docs-note__title">Checked against the official docs · not yet run on a live system</p>
  <p>Every claim on this page is backed by an official Jedox page linked next to it. We haven't run these steps on a live install.</p>
</aside>

<figure>
<picture>
  <source srcset="../clear-a-cube-slice-safely.svg" type="image/svg+xml">
  <source srcset="../clear-a-cube-slice-safely.webp" type="image/webp">
  <img src="../clear-a-cube-slice-safely.png" alt="Jedox mascot in a purple blazer holding a glowing cube, beside the title Clear a cube slice safely." width="1200" height="630">
</picture>
</figure>

From Jedox 2026.1, **Clear all** in Modeler no longer checks element-level rights. It empties the entire cube in one step, including cells a planner cannot normally view or edit. On a shared planning cube, one click can wipe another plant's actuals, the budget, and every other period. This note turns the official change into a short shared-cube rule and a safer click path: **Clear selection**.

## What you'll build

- A shared-cube rule for who may use Clear all, and who must use Clear selection instead.
- The Modeler click path to clear only one slice, using the official Clear cube dialog.

## Before you start

!!! info "You'll need"
    - Jedox 2026.1 or later. The change is listed as affecting version 2026.1, announced in September 2026, on Jedox's [Deprecations and Breaking Changes](https://knowledgebase.jedox.com/jedox/deprecated-features.htm) page (updated 24 November 2026). The same change appears in the September 2026 section of the [2026.1 Platform Release Notes](https://knowledgebase.jedox.com/release-notes/release-notes-2026-1.htm) (updated 26 November 2026).
    - Access to [Modeler](https://knowledgebase.jedox.com/jedox/modeling/modeler-overview.htm) and to the cube you intend to clear.
    - A **copy**, not the shared planning cube. Clear all and Clear selection both delete values. Practice first on a test database you can afford to empty.

!!! warning "This will delete cube values"
    Clear all empties the whole cube. Clear selection deletes the cells in the slice you pick. Official docs do not describe an undo step in the Clear cube dialog, so work on a copy until you are sure of the slice.

To make that copy, right-click the database in Modeler and choose **Download database...**, as described in [Downloading a Database](https://knowledgebase.jedox.com/jedox/maintenance/download-database.htm). Then [upload](https://knowledgebase.jedox.com/jedox/modeling/managing-databases.htm) the zip as a new database with a different name, and run the clear there. You can also [schedule a database backup](https://knowledgebase.jedox.com/jedox/maintenance/scheduler-database-backup.htm) from the same context menu if you want a recurring backup. Do not practice this on the live shared cube.

This is **Modeler** behavior. It is not a walkthrough of an Integrator cube load.

## The sample scenario

Take a plant planner at fictional FDH Motors who works in the documented cube `MOTORS_COST`, which has the dimensions Version, Period, Plant, Model, and Measure. Plant rolls up as All Plants > `P100`, `P200`, and `P300`. She has element rights only on plant `P100` (Northfield).

March 2026 actuals are about to be reloaded. In the sample dictionary, the all-plants 2026-03 Actual plant cost is 1,236,450.39. That's context only, not the `P100` slice, and `MOTORS_COST` isn't shipped as cube data.

If the planner opens the Clear cube dialog and chooses **Clear all**, the official behavior since 2026.1 is that the entire cube is cleared, including `P200` and `P300`, and every other period and version, regardless of her element rights. She should instead select Period `2026-03`, Plant `P100`, and Version `Actual`, only the elements she is allowed to clear, and then use **Clear selection**.

<p class="diagram-swipe">Swipe to see the full diagram →</p>
<div class="diagram-frame">
<figure class="diagram-scroll" style="--diagram-min-width: 700px" tabindex="0" aria-label="What the two buttons wipe on MOTORS_COST">
  <img src="../clear-all-vs-clear-selection.svg" alt="Two side-by-side grids of the fictional cube MOTORS_COST, version Actual. Plants P100, P200, and P300 are columns and periods 2026-02, 2026-03, and 2026-04 are rows. Clear all shows every cell empty. Clear selection shows only the P100 by 2026-03 cell empty, and every other cell still filled." width="1240" height="560">
</figure>
<span class="diagram-chevron" aria-hidden="true">›</span>
</div>

## 1. The shared-cube rule

Jedox is explicit about who should touch Clear all. From [Deprecations and Breaking Changes](https://knowledgebase.jedox.com/jedox/deprecated-features.htm):

> "Clear all" now clears the entire cube in a single operation, regardless of user rights to view or edit certain elements. To limit the action to only those elements that a user has rights for, "Clear selection" should be used. Jedox recommends that only users with full cube access use "Clear all".

The companion page [Deleting Data](https://knowledgebase.jedox.com/jedox/planning/deleting-data.htm) (updated 24 September 2026) says the same thing, and adds how Clear selection checks rights:

> To limit clearing to only the elements a user has rights to, double-click the dimension to select specific elements, then use Clear selection. Clear selection checks the user's rights against each selected element, the same check performed during splashing #0. If the user lacks sufficient rights to an element in the selection, the action returns a permission error instead of clearing it. Jedox recommends that only users with full access to the cube use Clear All.

Put that into a rule you can pin next to the cube:

| Who | What they may use | What they must not use |
|---|---|---|
| Users with full access to the cube | Clear all, when the intent really is to empty the whole cube | Clear all as a shortcut to "clear my month" |
| Everyone else (element rights on only part of the cube) | Clear selection, with only the elements they are allowed to clear | Clear all |

If your planners only need to wipe their own plant or their own month before a reload, they should not have a reason to click Clear all.

## 2. Clear only the slice you mean

Jedox documents two ways to delete values in a cube: splashing `#0` in a Jedox view, and the **Clear cube...** command in Modeler. This section is the Modeler path, from [Deleting Data](https://knowledgebase.jedox.com/jedox/planning/deleting-data.htm).

1. Open Modeler and find the cube. In our scenario that is `MOTORS_COST`, on the test copy of the database.
2. Right-click the cube and choose **Clear cube...** from the context menu.
3. Double-click each dimension you want to limit, and select only the elements that belong in the slice. For the planner's March reload, select Period `2026-03`, Plant `P100`, and Version `Actual`. Select only elements she is allowed to clear.
4. Click **OK** to return to the Clear cube dialog.
5. If the selection is wrong, click **Reset selection** and start the element pick again. If it is right, click **Clear selection**.
6. Wait for the completion message. Official docs note that a large selection or a large cube can take up to a few minutes.
7. Refresh any open view. The docs say you may need to, or you will still see the old values.

Do not choose **Clear all** in this dialog unless you have full cube access and you intend to empty the cube.

Keep the selection as narrow as the reload. Official docs do not say what is in scope when a dimension is left unselected in the Clear cube dialog, or what Clear selection does if you pick a consolidation such as a year or All Plants and lack rights to some of its children. Until you have checked both on a test copy, select every element that defines the slice. For this reload, that means Period `2026-03`, Plant `P100`, and Version `Actual`. Prefer those base elements over a year or All Plants consolidation.

## Check the result

We have not run this on a live Jedox system, so there is no post-clear cube total to quote. On your test copy, check the slice by eye in a view (refresh it first):

- After **Clear selection** on Period `2026-03`, Plant `P100`, and Version `Actual`: values for `P200` and `P300`, and for other periods and versions, should still be there. The `P100` / `2026-03` / `Actual` slice should be empty and ready for the reload.
- After **Clear all**: the whole cube is empty. That is the official behavior since 2026.1, including cells the user cannot normally view or edit. If you see that on the shared cube, stop. Restore from the database file you downloaded before you started, using the official [Restore database](https://knowledgebase.jedox.com/jedox/modeling/managing-databases.htm) steps. Official restore overwrites database, cube, and dimension properties, but it does not restore database Security settings, undo locks, or Integrator drillthrough settings. Security settings may need Jedox Support; drillthrough settings have to be adjusted in the Integrator project.

If Clear selection returns a permission error, the official wording is that the user lacks sufficient rights to an element in the selection, and "the action returns a permission error instead of clearing it." Official docs do not say whether other selected elements in that same click were also left uncleared. After a permission error, refresh the view and check the slice before you continue. Then narrow the selection to elements the user is allowed to clear, or ask someone with the right access to run it.

## If it doesn't match

- **Other plants or other months disappeared after a clear:** Clear all was used, or the selection was wider than the intended slice. Restore the test database from the copy, then redo the steps with an explicit Period, Plant, and Version selection.
- **The view still shows the old numbers:** the view has not been refreshed. Official docs say you may need to refresh an existing view after Clear cube.
- **Clear selection returns a permission error:** the selection includes an element the user cannot clear. Official docs say the action returns a permission error instead of clearing that element; they do not say whether the rest of the selection was cleared. Refresh the view and check the slice, then tighten the selection (for example to `P100` only) rather than switching to Clear all.
- **The clear sits there for a while:** official docs say a large selection or cube can take up to a few minutes. Wait for the completion message before you assume it failed.

## Wrap-up

Three habits keep a shared planning cube safe after this 2026.1 change: only users with full cube access use Clear all; everyone else uses Clear selection; and you always practice a destructive clear on a database copy first.

**Next:** [From Snowflake to Jedox](snowflake-to-jedox.md) is a different path: an Integrator job that clears a slice and then loads fresh actuals. This note stays on the Modeler dialog.
