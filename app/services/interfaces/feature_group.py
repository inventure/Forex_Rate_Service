from abc import ABC, abstractmethod


class FeatureGroup(ABC):
    @abstractmethod
    def make_features(self):
        raise NotImplementedError
