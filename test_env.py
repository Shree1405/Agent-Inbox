import unittest
from env import AWDSEnv
from models import Action

class TestEmailEnv(unittest.TestCase):
    def setUp(self):
        self.env = AWDSEnv(task_mode="easy")
        self.env.reset()

    def test_triage_action(self):
        # Triage first email
        action = Action(action_id=1, action_type="triage_email", item_id=1, category="bug", priority=1)
        res = self.env.step(action)
        
        email = next(e for e in res.observation.inbox if e.id == 1)
        self.assertEqual(email.status, "triaged")
        self.assertEqual(email.category, "bug")
        self.assertGreater(res.reward, 0)

    def test_extract_action(self):
        # Triage then extract
        self.env.step(Action(action_type="triage_email", item_id=1, category="bug", priority=1))
        
        action = Action(action_type="extract_task", item_id=1, description="Fix login", deadline=5)
        res = self.env.step(action)
        
        self.assertEqual(len(res.observation.tasks), 1)
        self.assertEqual(res.observation.tasks[0].description, "Fix login")
        self.assertGreater(res.reward, 0)

    def test_invalid_action(self):
        # Action on non-existent email
        action = Action(action_type="triage_email", item_id=999, category="spam")
        res = self.env.step(action)
        self.assertLess(res.reward, 0)

    def test_termination(self):
        self.env.reset()
        for i in range(11): # Max steps is 10
            res = self.env.step(Action(action_type="delay_task", item_id=None))
        self.assertTrue(res.done)

if __name__ == "__main__":
    unittest.main()
