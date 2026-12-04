from django.test import TestCase
from django.urls import reverse

from .nuancier import FAMILLES


class ColorPrintBasicsTests(TestCase):
    def test_swatches_link_and_families(self):
        url = reverse("color_control_swatches")
        self.assertContains(self.client.get(reverse("color_control")), f'href="{url}"')
        default = self.client.get(url)
        for numero in range(101, 105):
            self.assertContains(default, f"SEAKE-{numero}")
        self.assertNotContains(default, "SEAKE-157")
        self.assertContains(default, '<h2>Planche 01</h2>')
        self.assertContains(default, f'href="{reverse("color_control_pantone")}"')
        self.assertNotContains(default, ">Jaunes</a>")
        self.assertNotContains(default, ">Citron doux<")
        self.assertContains(default, 'aria-current="page"', count=1)
        other = self.client.get(url, {"famille": "verts"})
        self.assertContains(other, "SEAKE-177")
        self.assertNotContains(other, "SEAKE-103")
        self.assertContains(self.client.get(url, {"famille": "bleus"}), "SEAKE-157")
        self.assertContains(self.client.get(url, {"famille": "inconnue"}), "SEAKE-103")

    def test_library_has_one_unique_swatch_per_code_and_searches_across_families(self):
        teintes = [teinte for _, planche in FAMILLES.values() for teinte in planche]
        self.assertEqual([code for code, _, _ in teintes], [str(n) for n in range(101, 301)])
        self.assertEqual(len({hex_value for _, _, hex_value in teintes}), 200)
        self.assertTrue(all(len(planche) == 10 for _, planche in FAMILLES.values()))
        url = reverse("color_control_swatches")
        for q in ("SEAKE-200", "SEAKE\u2011200", "charbon", "#282b2e"):
            response = self.client.get(url, {"q": q})
            self.assertContains(response, "<strong>SEAKE-200</strong>", count=1)
            self.assertNotContains(response, "<strong>SEAKE-101</strong>")
        self.assertContains(self.client.get(url, {"q": "inconnue"}), "Aucune teinte")
        self.assertContains(self.client.get(url, {"q": "SEAKE-300"}), "<strong>SEAKE-300</strong>", count=1)

    def test_book_navigation_stops_at_the_first_and_last_planches(self):
        url = reverse("color_control_swatches")
        first = self.client.get(url)
        self.assertContains(first, 'class="swatch-fan swatch-fan--book"')
        self.assertContains(first, "<strong>SEAKE-101</strong>")
        self.assertNotContains(first, ">HEX<")
        self.assertContains(first, 'rel="next"')
        self.assertNotContains(first, 'rel="prev"')

        last = self.client.get(url, {"famille": list(FAMILLES)[-1]})
        self.assertContains(last, "<h2>Planche 20</h2>")
        self.assertContains(last, "<strong>SEAKE-300</strong>")
        self.assertContains(last, 'rel="prev"')
        self.assertNotContains(last, 'rel="next"')

        search = self.client.get(url, {"q": "SEAKE-101"})
        self.assertNotContains(search, "swatch-fan--book")
        self.assertNotContains(search, 'class="swatch-turn"')

    def test_pantone_library_links_to_official_references_without_swatches(self):
        url = reverse("color_control_pantone")
        self.assertContains(self.client.get(reverse("color_control")), f'href="{url}"')
        response = self.client.get(url)
        for reference in ("101 C", "102 C", "103 C", "104 C", "286 C", "286 U", "286 CP"):
            self.assertContains(response, f">PANTONE {reference}</a>")
        self.assertContains(response, reverse("boutique") + "#echantillons-couleur")
        self.assertNotContains(response, 'class="swatch-fill"')

    def test_color_page_links_to_print_basics(self):
        course = reverse("color_control_courses")
        response = self.client.get(reverse("color_control"))
        self.assertContains(response, f'href="{course}#bases-impression"')

    def test_print_basics_are_available_alongside_the_existing_course(self):
        response = self.client.get(reverse("color_control_courses"))
        for anchor in (
            "bases-impression", "bases-flexo", "bases-offset", "bases-cmjn", "bases-pms", "bases-encres",
            "lecon-8",
        ):
            self.assertContains(response, f'id="{anchor}"', count=1)
        self.assertContains(response, "<details>")
        for reference in ("PANTONE 286 C", "PANTONE 286 U", "286 CP"):
            self.assertContains(response, reference)
