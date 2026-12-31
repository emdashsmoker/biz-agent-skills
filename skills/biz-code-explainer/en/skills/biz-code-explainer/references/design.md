# Diagram design direction

This is the design direction that the rendering scripts follow. Read it when you change the theme or review the rendered result. The criteria for the text in the diagrams are in references/writing.md.

## Message of a page

One page delivers one message. The message is the headline at the top of the page, and the criteria for writing it are in references/writing.md. The diagram holds only elements that support the headline.

## Layout

- A page has a ratio of 16 by 9, and its internal coordinates are 1280 wide and 720 high. The left and right margins are 48 units (0.5 inches) and the top and bottom margins are 30 units.
- The document title and the headline are at the top of the page, the diagram in the middle, and the scope and the legend at the bottom. On a page with business rules marked "(instruction)" or "(guide)", the meaning of the mark is shown at the top right, or in the legend at the bottom if there is no room.
- A business process diagram uses rows for the responsible parties and columns for the order of the stages. The reader follows the order from left to right.
- An architecture diagram uses rows for the layers. When an upper layer uses a lower layer, the reader sees the direction of dependency from the position.
- The size of an element box is calculated from the amount of text. If a diagram does not fit on one page, group its elements under parent elements and divide them into detail diagrams.

## Colors

The default theme uses only shades of one navy blue. A difference in color means only a difference in element kind.

| Name | Default | Use |
|---|---|---|
| ink | #1A1A1A | Body text |
| muted | #4D4D4D | Code wording, footer wording |
| deep | #2E4873 | Element ids, group names, relation lines |
| base | #6B8EC2 | Box borders |
| mid | #B4C6E0 | Data store fill, table rules |
| light | #DCE5F2 | Decision fill, group dividers |
| faint | #F2F5FA | Shared function fill |
| paper | #FFFFFF | Background, default box fill |

- Choose colors so that text has a contrast of at least 4.5 to 1 with the background and lines at least 3 to 1.
- If brand colors are needed, set values under the same names in the theme of the code map in the `#RRGGBB` format. Both HTML and PPTX read this format, and a value in another format causes an error before rendering. Confirm with the user before you add another color family.

```json
"theme": {"font_family": "Noto Sans KR", "font_stack": "'Noto Sans KR',sans-serif", "deep": "#2E4873"}
```

Items that the theme does not set keep their defaults. font_family is the font name written to PPTX, and font_stack is the list of fonts written to HTML and SVG.

## Text

- All text is set at 12pt (16 units) or larger so that it can be read on a meeting room screen. If there is room left, the script enlarges the text of the whole diagram together.
- Text becomes smaller in the order of headline, group and element names, and descriptions. Size and position show how important the information is.
- Check which fonts are installed in the environment and set one in font_family and font_stack of the theme. The default is NanumGothic, which has both Latin and Korean glyphs. If NanumGothic is missing, set another installed font. For a diagram in Korean, it must have Korean glyphs. State the name of the substitute font in the report. A converter uses only installed fonts, so if the font you set is missing, the character widths change and the text may run out of its box.
- Line breaks are calculated from approximate character widths. Korean characters count as close to full width, and Latin letters and digits as a little over half of that, with some allowance.
- Text in a box follows the order of name, description, business rules, relations and code location. Business rules and relations, which can be several per box, are shown as a list with bullets, and lines from the second on are indented by the width of the bullet so that the start of each line shows where an item begins. The description and the code location, which are one per box, have no bullet.

## Relation lines

- Lines are drawn only for relations between neighboring stages, neighboring layers, or elements placed next to each other in the same row or column. Lines pass only through the empty space between boxes, so they do not overlap the boxes.
- A relation between distant elements is shown inside the source element together with its type, as in "(Next) number and name of the target element". Long lines that cross several boxes are hard for the reader to follow.
- A relation with a condition or a description is shown inside the source element as "(label) number and name of the target element". The name is written as well because the reader would have to look for the target if only the number were given.
- Every relation is listed in the table of evidence by relation in the code reference tables.
- Locations in the code reference tables are shown as the ranges written in the code map. If some lines of a range belong to another element or to the exclusion list, the number of lines that belong to the location is shown with it.

## How element kinds are shown

| Kind | Appearance |
|---|---|
| step, component, interface | White fill and solid border |
| decision | light fill |
| store | mid fill |
| support | faint fill |
| external | White fill and dashed border |

If a page has two or more kinds that look different, a legend is shown at the bottom of the page.

## Flat appearance

A diagram consists only of fills, borders and text. Shadows, gradients, 3D effects, decorative bands, icons and the like carry no information, so they are not used.

## Visual review

Convert the rendered result to images and look at them. If any place matches an item below, correct the code map and render again.

- Text that runs out of a box or the page, or is cut off
- A line break in the middle of a word that makes the text hard to read
- Boxes, lines and text that overlap
- A line for which it is hard to tell which box it starts from and which box it goes to
- A page whose elements are crowded on one side, which leaves a large empty space
- A page whose headline and diagram say different things

Consider the corrections in this order: shorten the descriptions, rearrange the columns or groups, divide into a detail diagram.
