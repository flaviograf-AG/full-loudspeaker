# The name "GRAF" on the head: short design

Status: approved by the owner 2026-12-25 ("yes, do GRAF"), on the mock-up of that day.

- **Intent (owner, 2026-12-25):** '"GRAF" sideways in times new roman at the bubble base, both sides of the bubble', with a
  screenshot marking the spot: on the base plate beside the bubble, by the cable letter.
- **Approaches:** cut in (engraved), or raised. Cut in, as the owner wants labels ("embossed under the surface",
  2026-12-23) and as the head's W and T are: a raised ledge on a face that stands upright in print needs supports.
- **The drawing:** TL v2's outlines of the same name (`printed-transmission-line-speaker` @ 5367d77, MIT, the same owner):
  Times New Roman made 0.17 mm bolder so a 0.4 mm nozzle prints its thinnest strokes, 51.4 x 13.3 mm, in
  `head/ornament_letters.json`; `head/ornament_letters.py` remakes them from the font (run 2026-12-25: identical file).
- **Where:** on the plate's top, once on each side, centred on the studs' line (x +-102 at y 43), between the front
  stud's rubber washer and the rear one's at the front end of its slot: 7.3 mm off each washer's room, 9.35 mm inside the
  plate's long edge, no plastic of the head within 8 mm above.
- **Reading (Claude's call):** read by someone standing at that side: the line to the reader's right, the letters' tops
  towards the bubble. The left one reads towards the front, the right one towards the back. No mirror.
- **Depth:** 0.5 mm, walls drawn in 0.1 mm. The plate's top stands upright in print (the head prints nose up), so the
  groove's walls under edges that face up in print lean 0.36 mm (36 degrees from flat): TL v2's 0.42 closed the floor
  of the G's thin lower stroke on the left side, where up in print runs along the line.
- **How:** `layout.NAME_*`, `name_point()`, `name_up_in_print()`, `washer_room_gap()`; the build's `plate_names()` cuts
  with `ornament.cutter` and checks with `engrave_cut` as the stripe and the cable letters are, and refuses a name that
  leaves the plate's flat top, comes within 3 mm of the edge or a washer's room, or has plastic within 8 mm above.
- **Checks:** `tests/test_layout.py::test_name_on_the_plate` (place, no mirror, reading direction, clearances);
  `tests/test_report.py::test_plate_name` (the built cut: depth, wall behind it, the volume share, both sides).

Prior art checked: nothing new is built: fontTools and shapely made the outlines (TL v2), `ornament.cutter` and
`engrave_cut` are the head's own.
