import unittest
from gesture_detector import PeaceGestureDetector

class TestPeaceGestureDetector(unittest.TestCase):
    def setUp(self):
        self.detector = PeaceGestureDetector()

    def test_mock_peace_sign(self):
        # Construct mock landmarks representing a peace sign gesture
        # All points are dicts with keys: 'x', 'y', 'z'
        # 0: Wrist, 9: Middle MCP
        coords = [{'x': 0.0, 'y': 0.0, 'z': 0.0} for _ in range(21)]
        
        # Set wrist and middle MCP for palm scale
        coords[0] = {'x': 0.0, 'y': 0.0, 'z': 0.0}
        coords[9] = {'x': 0.0, 'y': 0.4, 'z': 0.0} # palm_scale = 0.4
        
        # Index finger: extended
        # MCP (5), PIP (6), DIP (7), TIP (8)
        coords[5] = {'x': 0.1, 'y': 0.4, 'z': 0.0}
        coords[6] = {'x': 0.1, 'y': 0.6, 'z': 0.0}
        coords[7] = {'x': 0.1, 'y': 0.7, 'z': 0.0}
        coords[8] = {'x': 0.1, 'y': 0.8, 'z': 0.0}
        # dist(8, 5) = 0.4, dist(6, 5) = 0.2 -> extended
        
        # Middle finger: extended
        # MCP (9), PIP (10), DIP (11), TIP (12)
        coords[9]  = {'x': 0.0, 'y': 0.4, 'z': 0.0}
        coords[10] = {'x': 0.0, 'y': 0.6, 'z': 0.0}
        coords[11] = {'x': 0.0, 'y': 0.7, 'z': 0.0}
        coords[12] = {'x': 0.0, 'y': 0.8, 'z': 0.0}
        # dist(12, 9) = 0.4, dist(10, 9) = 0.2 -> extended
        
        # Ring finger: folded
        # MCP (13), PIP (14), DIP (15), TIP (16)
        coords[13] = {'x': -0.1, 'y': 0.4, 'z': 0.0}
        coords[14] = {'x': -0.1, 'y': 0.5, 'z': 0.0}
        coords[15] = {'x': -0.1, 'y': 0.48, 'z': 0.0}
        coords[16] = {'x': -0.1, 'y': 0.45, 'z': 0.0}
        # dist(16, 13) = 0.05, dist(14, 13) = 0.1 -> folded
        
        # Pinky finger: folded
        # MCP (17), PIP (18), DIP (19), TIP (20)
        coords[17] = {'x': -0.2, 'y': 0.4, 'z': 0.0}
        coords[18] = {'x': -0.2, 'y': 0.5, 'z': 0.0}
        coords[19] = {'x': -0.2, 'y': 0.48, 'z': 0.0}
        coords[20] = {'x': -0.2, 'y': 0.45, 'z': 0.0}
        # dist(20, 17) = 0.05, dist(18, 17) = 0.1 -> folded

        # Thumb: folded
        # Tip (4), Index MCP (5)
        coords[4] = {'x': 0.1, 'y': 0.2, 'z': 0.0}
        # dist(4, 5) = dist((0.1, 0.2, 0), (0.1, 0.4, 0)) = 0.2
        # ratio = 0.2 / 0.4 = 0.5 <= 0.95 -> folded
        
        is_peace, finger_states, ratios = self.detector._check_peace_sign(coords, 'Left')
        self.assertTrue(is_peace)
        self.assertTrue(finger_states['Index'])
        self.assertTrue(finger_states['Middle'])
        self.assertFalse(finger_states['Ring'])
        self.assertFalse(finger_states['Pinky'])
        self.assertFalse(finger_states['Thumb'])

    def test_mock_fist(self):
        # Set up a fist gesture where all fingers are folded
        coords = [{'x': 0.0, 'y': 0.0, 'z': 0.0} for _ in range(21)]
        coords[0] = {'x': 0.0, 'y': 0.0, 'z': 0.0}
        coords[9] = {'x': 0.0, 'y': 0.4, 'z': 0.0} # palm_scale = 0.4
        
        # Index: folded
        coords[5] = {'x': 0.1, 'y': 0.4, 'z': 0.0}
        coords[6] = {'x': 0.1, 'y': 0.5, 'z': 0.0}
        coords[8] = {'x': 0.1, 'y': 0.45, 'z': 0.0}
        
        # Middle: folded
        coords[9] = {'x': 0.0, 'y': 0.4, 'z': 0.0}
        coords[10] = {'x': 0.0, 'y': 0.5, 'z': 0.0}
        coords[12] = {'x': 0.0, 'y': 0.45, 'z': 0.0}

        # Ring: folded
        coords[13] = {'x': -0.1, 'y': 0.4, 'z': 0.0}
        coords[14] = {'x': -0.1, 'y': 0.5, 'z': 0.0}
        coords[16] = {'x': -0.1, 'y': 0.45, 'z': 0.0}
        
        # Pinky: folded
        coords[17] = {'x': -0.2, 'y': 0.4, 'z': 0.0}
        coords[18] = {'x': -0.2, 'y': 0.5, 'z': 0.0}
        coords[20] = {'x': -0.2, 'y': 0.45, 'z': 0.0}

        # Thumb: folded
        coords[4] = {'x': 0.1, 'y': 0.2, 'z': 0.0}
        
        is_peace, finger_states, ratios = self.detector._check_peace_sign(coords, 'Left')
        self.assertFalse(is_peace)
        self.assertFalse(finger_states['Index'])
        self.assertFalse(finger_states['Middle'])

if __name__ == '__main__':
    unittest.main()
