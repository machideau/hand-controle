class Smoother:
    def __init__(self, alpha=0.5):
        """
        Exponential Moving Average Smoother.
        :param alpha: Smoothing factor (0 < alpha <= 1). Lower = more smooth, less responsive.
        """
        self.alpha = alpha
        self.value = None

    def get_value(self, new_value):
        if self.value is None:
            self.value = new_value
        else:
            self.value = self.alpha * new_value + (1 - self.alpha) * self.value
        return self.value
