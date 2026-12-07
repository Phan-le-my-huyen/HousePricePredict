import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin


class ColumnSelector(BaseEstimator, TransformerMixin):
    def __init__(self, feature_names):
        self.feature_names = feature_names

    def fit(self, dataframe, labels=None):
        return self

    def transform(self, dataframe):
        return dataframe[self.feature_names].values


class MyFeatureAdder(BaseEstimator, TransformerMixin):
    """Tạo thêm đặc trưng miền bất động sản: TONG_SO_PHONG và DIEN_TICH_SAN_UOC_TINH."""
    def __init__(self, add_extra_features=True):
        self.add_extra_features = add_extra_features

    def fit(self, feature_values, labels=None):
        return self

    def transform(self, feature_values, labels=None):
        # Thứ tự cột: 0: area, 1: bedrooms, 2: bathrooms, 3: floors, 4: frontage_width
        area = feature_values[:, 0]
        bedrooms = feature_values[:, 1]
        bathrooms = feature_values[:, 2]
        floors = feature_values[:, 3]

        if self.add_extra_features:
            tong_so_phong = bedrooms + bathrooms
            dien_tich_san = area * floors
            feature_values = np.c_[feature_values, tong_so_phong, dien_tich_san]
        return feature_values