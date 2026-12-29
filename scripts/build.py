"""Regenerate every generated asset: hero, stats, status board, project cards and the chaos cluster."""

import chaos
import hero
import projects
import stats
import status

if __name__ == "__main__":
    hero.main()
    projects.main()
    stats.main()
    status.main()
    if not chaos.STATE.exists():
        chaos.save(chaos.fresh())
    chaos.render()
    print("profile assets regenerated")
