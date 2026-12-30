"""The tests: run  python -m unittest  in this folder."""
import unittest

import answers
import gini
import perceptron
from clothes import KINDS, pair_examples
from models import BEST_NETWORK, BEST_TREE, NETWORKS, TREES, make_network, make_tree, try_model


class TestPerceptron(unittest.TestCase):
    def test_predict(self) -> None:
        self.assertEqual(perceptron.predict([1.0, -2.0], 0.5, [2.0, 1.0]), 1)      # the sum is 0.5
        self.assertEqual(perceptron.predict([1.0, -2.0], 0.5, [1.0, 1.0]), 0)      # -0.5
        self.assertEqual(perceptron.predict([1.0, -2.0], 0.0, [2.0, 1.0]), 0)      # exactly 0: not above 0

    def test_one_epoch(self) -> None:
        # (1, 2) -> 1: says 0, so w = (1, 2), b = 1; (3, 0) -> 0: says 1, so w = (-2, 2), b = 0
        self.assertEqual(perceptron.train([[1.0, 2.0], [3.0, 0.0]], [1, 0], 1.0, 1), ([-2.0, 2.0], 0.0, [2]))

    def test_eta(self) -> None:
        self.assertEqual(perceptron.train([[1.0, 2.0]], [1], 0.5, 1), ([0.5, 1.0], 0.5, [1]))

    def test_stops_without_mistakes(self) -> None:
        X, y, _, _ = pair_examples(1, (1, 8), 200, 0)
        w, b, mistakes = perceptron.train(X, y, 1.0, 1000)
        self.assertEqual(mistakes[-1], 0)
        self.assertNotIn(0, mistakes[:-1])
        self.assertEqual([perceptron.predict(w, b, x) for x in X], y)

    def test_stops_at_max_epochs(self) -> None:
        X = [[0.0, 0.0], [0.0, 1.0], [1.0, 0.0], [1.0, 1.0]]
        self.assertEqual(len(perceptron.train(X, [0, 1, 1, 0], 1.0, 20)[2]), 20)
        self.assertEqual(X, [[0.0, 0.0], [0.0, 1.0], [1.0, 0.0], [1.0, 1.0]])


class TestGini(unittest.TestCase):
    def test_gini(self) -> None:
        for y, expected in (([], 0.0), ([1, 1, 1], 0.0), ([0, 1, 1, 0], 0.5), ([1, 0, 0, 0], 0.375), ([0, 1, 2], 2 / 3)):
            with self.subTest(y=y):
                self.assertAlmostEqual(gini.gini(y), expected)

    def test_score(self) -> None:
        self.assertAlmostEqual(gini.score([1.0, 2.0, 3.0, 4.0], [0, 0, 1, 1], 2.5), 0.0)
        self.assertAlmostEqual(gini.score([1.0, 2.0, 3.0, 4.0], [0, 1, 1, 1], 2.0), 0.25)    # 2 answers yes
        # groups of 5 (3 ones) and 1 (a zero): 5/6 * 0.48 + 1/6 * 0
        self.assertAlmostEqual(gini.score([1.0, 2.0, 3.0, 4.0, 5.0, 6.0], [1, 0, 1, 0, 1, 0], 5.5), 0.4)

    def test_best_threshold(self) -> None:
        threshold, score = gini.best_threshold([5.0, 1.0, 4.0, 2.0], [1, 0, 1, 0])
        self.assertAlmostEqual(threshold, 3.0)
        self.assertAlmostEqual(score, 0.0)

    def test_repeated_values(self) -> None:
        threshold, score = gini.best_threshold([1.0, 1.0, 1.0, 2.0], [0, 0, 1, 1])
        self.assertAlmostEqual(threshold, 1.5)
        self.assertAlmostEqual(score, 1 / 3)

    def test_tie(self) -> None:
        self.assertAlmostEqual(gini.best_threshold([3.0, 1.0, 2.0], [0, 0, 1])[0], 1.5)


class TestModels(unittest.TestCase):
    def test_tree(self) -> None:
        tree = make_tree(4, 3, "entropy")
        self.assertEqual(type(tree).__name__, "DecisionTreeClassifier")
        self.assertEqual((tree.max_depth, tree.min_samples_leaf, tree.criterion, tree.random_state), (4, 3, "entropy", 0))

    def test_network(self) -> None:
        net = make_network((16, 8), 0.02, 30, 0.5)
        self.assertEqual(type(net).__name__, "MLPClassifier")
        self.assertEqual((net.hidden_layer_sizes, net.learning_rate_init, net.max_iter, net.alpha, net.random_state),
                         ((16, 8), 0.02, 30, 0.5, 0))

    def test_try_model(self) -> None:
        X, y = [[0.0], [1.0], [2.0], [3.0]], [0, 0, 1, 1]
        training, validation = try_model(make_tree(), X, y, [[0.5], [2.5], [2.6], [2.7]], [0, 1, 1, 0])
        self.assertAlmostEqual(training, 1.0)
        self.assertAlmostEqual(validation, 0.75)

    def test_enough_settings(self) -> None:
        self.assertGreaterEqual(len({str(make_tree(**s)) for s in TREES}), 8, "at least 8 different trees")
        self.assertGreaterEqual(len({str(make_network(**s)) for s in NETWORKS}), 8, "at least 8 different networks")

    def test_best_are_in_the_lists(self) -> None:
        self.assertIn(BEST_TREE, TREES)
        self.assertIn(BEST_NETWORK, NETWORKS)


class TestAnswers(unittest.TestCase):
    """These tests check only that every answer is there and has the right form, not that it is right."""

    def check(self, names: str, kinds: tuple[type, ...]) -> None:
        for name in names.split():
            with self.subTest(answer=name):
                self.assertIn(type(getattr(answers, name)), kinds)

    def test_team(self) -> None:
        self.check("TEAM", (int,))
        self.assertTrue(answers.MEMBERS, "write the members of your team")
        self.assertTrue(answers.AI_TOOLS, "declare the AI tools that you used, or that you used none")

    def test_numbers(self) -> None:
        self.check("FIRST_PAIR_EPOCHS SECOND_PAIR_WRONG ONE_QUESTION_WRONG KINDS_WITH_DEPTH_2 NETWORK_WEIGHTS", (int,))
        self.check("IMPURITY_YES IMPURITY_NO TREE_TEST NETWORK_TEST", (int, float))

    def test_settings(self) -> None:
        self.assertIn(answers.MOST_OVERFIT_TREE, TREES)
        self.assertIn(answers.MOST_OVERFIT_NETWORK, NETWORKS)

    def test_choices(self) -> None:
        for name in ("SAME_MISTAKES MORE_EPOCHS LOWER_SCORE DEEPER_TREES TOO_SMALL TOO_LARGE WHY_A_TEST_SET "
                     "IN_FAVOUR_OF_TREES").split():
            with self.subTest(answer=name):
                self.assertIn(getattr(answers, name), ("a", "b", "c", "d"))

    def test_kinds(self) -> None:
        self.assertIn(answers.HARDEST_KIND, KINDS)
        self.assertIn(answers.TAKEN_FOR, KINDS)


if __name__ == "__main__":
    unittest.main()
