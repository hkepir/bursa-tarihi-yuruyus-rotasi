"""BinaryMinHeap birim testleri."""

import random
import unittest

from algorithms.binary_min_heap import BinaryMinHeap


class BinaryMinHeapTests(unittest.TestCase):
    def test_decrease_key_example_from_plan(self):
        heap = BinaryMinHeap(6)
        for item, priority in ((3, 1), (0, 4), (5, 2), (1, 7), (2, 5)):
            heap.push(item, priority)

        heap.decrease_key(2, 0)

        self.assertEqual([heap.pop() for _ in range(5)], [(2, 0), (3, 1), (5, 2), (0, 4), (1, 7)])

    def test_pop_from_empty_heap_raises(self):
        with self.assertRaises(IndexError):
            BinaryMinHeap(1).pop()

    def test_random_operations_match_reference(self):
        # Her adımda yığını, en küçüğü doğrudan arayan basit bir sözlükle karşılaştırır.
        # Öncelik aralığı dar olduğu için eşitlik durumları da sık sınanır.
        rng = random.Random(0)
        heap, reference = BinaryMinHeap(50), {}

        def pop_and_compare():
            expected = min(reference, key=lambda item: (reference[item], item))
            self.assertEqual(heap.pop(), (expected, reference.pop(expected)))

        for _ in range(5000):
            item, priority = rng.randrange(50), rng.randint(0, 100)
            if item not in reference:
                heap.push(item, priority)
                reference[item] = priority
            elif priority < reference[item]:
                heap.decrease_key(item, priority)
                reference[item] = priority
            else:
                pop_and_compare()
            self.assertEqual(len(heap), len(reference))
            self.assertEqual(item in heap, item in reference)
        while reference:
            pop_and_compare()


if __name__ == "__main__":
    unittest.main()
