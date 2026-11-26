import unittest
from main import Parcel, prioritize_parcels, knapsack_select, dijkstra, nearest_neighbor_route

class PlannerTests(unittest.TestCase):
    def test_sorting(self):
        ps = [Parcel("B","X",1,5,1,1), Parcel("A","X",3,5,1,1), Parcel("C","X",1,2,1,1)]
        self.assertEqual([p.parcel_id for p in prioritize_parcels(ps)], ["C","A","B"])

    def test_knapsack_capacity(self):
        ps = [Parcel("A","X",1,1,3,4), Parcel("B","Y",1,2,4,5), Parcel("C","Z",1,3,2,3)]
        chosen, value, _ = knapsack_select(ps, 5)
        self.assertLessEqual(sum(p.weight for p in chosen), 5)
        self.assertEqual(value, 7)

    def test_dijkstra(self):
        g = {"A":{"B":2,"C":8}, "B":{"A":2,"C":3}, "C":{"A":8,"B":3}}
        dist, prev = dijkstra(g, "A")
        self.assertEqual(dist["C"], 5)

    def test_route(self):
        g = {"D":{"A":2,"B":5}, "A":{"D":2,"B":1}, "B":{"D":5,"A":1}}
        route, dist = nearest_neighbor_route(g, "D", ["A","B"])
        self.assertEqual(route[0], "D")
        self.assertEqual(route[-1], "D")
        self.assertEqual(set(route), {"D","A","B"})

if __name__ == "__main__":
    unittest.main()
