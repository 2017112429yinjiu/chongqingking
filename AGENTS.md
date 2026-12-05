# 山城百货

- The independent store now opens its LAN room menu by default. See `docs/next-project/department-store/LAN.md` for the Windows candidate, role and layout checks, stock census and three-process ENet tests. Keep the single-player walkthrough entry and the earlier whitebox, finish and stock evidence.

- The department store now starts a seeded indoor layout. See `docs/next-project/department-store/STOCK.md` for the player's receiving-wall flicker, both walks, the rejected stool slot, and the full slot clearance check. Preview keys 1 and 2 select seeds 1205 and 1210. Use `work/department_store/qa/verify.ps1 -Run <fresh_name> -LayoutSeed <seed> -Art`.

- The separate department store in `work/department_store` has a first material and lighting pass. See `docs/next-project/department-store/FINISHES.md` for the sealed whitebox walk, same-view artwork, moved-stool shadows and measured frame times. Use the store's own `qa/verify.ps1 -Run <fresh_name> -Art` for this stage.
