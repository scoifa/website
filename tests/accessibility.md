# Browser checks for the guides

Use a clean browser profile and a [local preview](../README.md#preview).
Record browser versions, which pages you tried and anything you could
not finish. These checks use the shipped examples and need no account.

## Publishing guide with a screen reader

On the [publishing guide](https://scoifa.github.io/website/publish/), start
in browse mode. Check the landmarks and walk the headings in order. Reload
with no fragment in the address before trying the skip link.

The following observations are from Orca 51.2 with Chrome for Testing
160.0.8195.19 on Linux. The quoted strings come from Orca's speech output
log. Other combinations may use different wording.

1. Orca reported nine landmarks and eight headings. The browser accessibility
   tree included the banner, Main navigation, main content, Publishing steps
   navigation, four named sections and the footer. With **H**, the levels
   were 1, 2, 3, 2, 2, 3, 2, 3. The first heading was “Publish a student
   project site” and the last was “Restore a working version”.
2. Press **Tab** and **Enter** on “Skip to content” (link). Orca said
   “main content” and read the level-one heading. The next Tab reached
   “Create” in the publishing steps.
3. Continue with **Tab** to “Download index.html” (link), then “Create a
   minimal page directly in GitHub” (toggle button collapsed). Press
   **Enter**. Orca said “expanded”.
4. Press **Tab** for “Example index.html code”. Use **Shift+Tab** to return
   to the toggle button, now announced as expanded. **Enter** produced
   “collapsed”.

In this combination, repeatedly pressing **M** from the banner reread
the header links. Use the skip link or **H** to move on. Check whether
the next landmark is announced distinctly on other browser and screen
reader combinations before changing the markup.

## Launch pages at 200% zoom

Open Community, Docs and Infrastructure. Double the browser zoom, then
repeat with the following user styles applied together. Check every heading
and link for clipping or overlap. Tab through all links, including the skip
link, and make sure focus is visible and the page never scrolls sideways.

```css
* {
  line-height: 1.5 !important;
  letter-spacing: 0.12em !important;
  word-spacing: 0.16em !important;
}

p {
  margin-bottom: 2em !important;
}
```

Chrome for Testing 160.0.8195.19 on Linux went from a 1366 × 813 viewport
to 683 × 406 CSS pixels at 200%. All 57 links across the three pages were
reachable in both passes, with visible focus and no horizontal overflow.

## Mobile and print

At 320 CSS pixels, check the publishing guide again with and without the
spacing overrides. The sample project address should wrap within step 2.
The code sample can scroll inside its own focused box.

Save the guide as an A4 PDF at 100% with 15 mm margins, first with the code
example closed and then open. Both copies should include the HTML example,
link destinations, all three troubleshooting entries and recovery steps.
Check that headings stay with the instructions and that long addresses and
code fit. Chromium 161.0.8219.4 produced the same text in both copies.
