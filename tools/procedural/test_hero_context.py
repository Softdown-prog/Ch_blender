import unittest
from hero_context import choose_positions


class HeroContextTests(unittest.TestCase):
    def test_walkable_separated_positions(self):
        tiles=[dict(ground="grass",tree=False,rock=False,glacier=False) for _ in range(256)]
        tiles[8*16+4]["rock"]=True
        positions=choose_positions(tiles)
        self.assertEqual(len(positions),3)
        self.assertNotIn((4,8),positions)
        self.assertEqual(positions,choose_positions(tiles))
        for i,(x,y) in enumerate(positions):
            self.assertTrue(all((x-a)**2+(y-b)**2>=9 for a,b in positions[:i]))

    def test_no_safe_tile(self):
        with self.assertRaises(ValueError):
            choose_positions([dict(ground="water",tree=False,rock=False,glacier=False) for _ in range(256)])


if __name__=="__main__":
    unittest.main()
