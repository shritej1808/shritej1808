"""Regenerate everything: stats first (other cards read data/stats.json), then the fun stuff, then README sections."""

import daily
import fun_hero
import horoscope
import pet
import projects
import stats
import status

if __name__ == "__main__":
    stats.main()
    status.main()
    projects.main()
    fun_hero.main()
    horoscope.main()
    if not pet.STATE.exists():
        pet.save(pet.fresh())
    pet.render()
    daily.main()
    print("profile regenerated")
