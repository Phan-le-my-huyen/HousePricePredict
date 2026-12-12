
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from sklearn.model_selection import (
    GroupShuffleSplit,
    GroupKFold,
)

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1])
)

from machine_learning.train_model import (
    DATA_PATH,
    ALL_FEATURES,
    prepare_features,
    normalize_ward,
)


class TestMLTraining(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.df = pd.read_csv(DATA_PATH).dropna(
            subset=["price", "area"]
        ).copy()

        cls.X = prepare_features(
            cls.df
        ).reset_index(drop=True)

        cls.y = cls.df["price"].reset_index(drop=True)

        cls.groups = pd.util.hash_pandas_object(
            cls.X[ALL_FEATURES],
            index=False
        ).to_numpy()

        splitter = GroupShuffleSplit(
            n_splits=1,
            test_size=0.2,
            random_state=42
        )

        cls.train_idx, cls.test_idx = next(
            splitter.split(
                cls.X,
                cls.y,
                groups=cls.groups
            )
        )

    # 1. Kiem tra du lieu
    def test_dataset(self):
        self.assertGreater(len(self.df), 0)
        self.assertEqual(len(self.X), len(self.y))
        self.assertTrue(np.isfinite(self.y).all())
        self.assertTrue((self.y > 0).all())

    # 2. Kiem tra bien muc tieu
    def test_target_not_in_features(self):
        self.assertNotIn("price", self.X.columns)
        self.assertEqual(
            list(self.X.columns),
            ALL_FEATURES
        )

    # 3. Kiem tra Train/Test khong trung dong
    def test_train_test_indices(self):
        train = set(self.train_idx)
        test = set(self.test_idx)

        self.assertEqual(len(train & test), 0)

        self.assertEqual(
            len(train) + len(test),
            len(self.X)
        )

    # 4. Kiem tra Train/Test khong trung nhom
    def test_train_test_groups(self):
        train_groups = set(
            self.groups[self.train_idx]
        )

        test_groups = set(
            self.groups[self.test_idx]
        )

        overlap = train_groups & test_groups

        print(
            f"\nSo nhom trung Train/Test: {len(overlap)}"
        )

        self.assertEqual(len(overlap), 0)

    # 5. Kiem tra 5 fold Cross-Validation
    def test_cross_validation_groups(self):
        X_train = self.X.iloc[self.train_idx]
        y_train = self.y.iloc[self.train_idx]
        groups_train = self.groups[self.train_idx]

        cv = GroupKFold(n_splits=5)

        fold_count = 0

        for train, validation in cv.split(
            X_train,
            y_train,
            groups=groups_train
        ):
            train_groups = set(groups_train[train])
            val_groups = set(groups_train[validation])

            self.assertEqual(
                len(train_groups & val_groups),
                0
            )

            fold_count += 1

        self.assertEqual(fold_count, 5)

    # 6. Kiem tra chuan hoa phuong
    def test_normalize_ward(self):
        self.assertEqual(
            normalize_ward("Phường 01"), "1"
        )

        self.assertEqual(
            normalize_ward("P. 02"), "2"
        )

        self.assertEqual(
            normalize_ward(None), "NO INFO"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
