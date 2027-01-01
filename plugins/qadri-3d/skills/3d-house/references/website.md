# The website

`site.cjs init` writes `site.json` with facts for every room: size, fittings, windows, and which
rooms its doors lead to. You write the words. `build` stops if any are blank, and lists claims
and numbers that are not in the plan. `init` refuses to overwrite, so your words are safe.

## Writing

Write as a good estate agent talks on a viewing: what is here, where it is, why that is useful.

| Field | Write |
|---|---|
| `headline` | the plainest true claim that sets this house apart, under 60 letters |
| `description` | 120 to 158 letters for search results |
| `lede` | two or three sentences that would be enough on their own: floors, bedrooms, materials, plot |
| `floors[].text` | how the floor works: what is near what, who uses it |
| `rooms[].text` | one or two sentences: light, what is fitted, what it connects to |
| `build[].text` | one or two sentences on what is happening in that picture |
| `specs` | only finishes, sizes and services on the drawings or given by the owner |
| `questions` | real buyer questions with answers the plan supports |

Good: "Counters on two walls and an island in the middle, with windows on two sides. The laundry
is through its own door."
Bad: "A stunning gourmet kitchen, perfect for entertaining."

Every sentence must be checkable against the plan or a picture. Do not repeat the size (it is
shown above the text). Never write price, completion dates, views, schools or planning status
unless the owner gave them. Set `"skip": true` on store rooms not worth a mention. Set `"picture": false` on a room whose
picture is mostly wall: it is then listed by name, size and text only.

## Look

`theme` in `site.json` sets colours and fonts. Take them **from the house**: page colour from the
lightest wall finish, accent from the strongest natural colour (door, metal, planting), night
colour from the dusk sky. Keys: `bg ink muted line accent on-accent accent-2 night radius display body`.
Body text needs 4.5:1 contrast. Two houses should not come out looking the same.

The order is fixed because it answers a buyer's questions in turn: the finished house, how it is
built, each floor with its plan, specification, questions, the 3D walk.

## Publishing

- `url`: the real public address, ending in `/`. `cta`: only a link the owner gave.
- `"private": true` hides the site from search engines. It does **not** stop someone who has the link.
- Leave out the owner's name, exact address, and architect's stamps unless the owner asks.
- `site/` is plain files with a strict security policy in `_headers` (Cloudflare Pages, Netlify).
  It asks for nothing from other sites. Zip it, or copy it into the host's project.
- Pictures carry a version tag, so replaced pictures show at once.
- After publishing, open the live address, on a phone width too, and check the walk starts.
