class GripperFilter:
    """Chỉ đổi đóng/mở khi tín hiệu tin được và giữ đủ lâu; còn lại giữ lệnh cũ."""

    def __init__(self, close=0.35, open_=0.55, hold=0.15, min_score=0.8):
        self.close, self.open_ = close, open_
        self.hold, self.min_score = hold, min_score
        self.closed, self.since = False, None

    def update(self, now, ratio=None, score=0.0):
        """ratio=None nghĩa là không thấy tay. Trả về (đang đóng, tín hiệu tin được)."""
        if ratio is None or score < self.min_score:
            self.since = None
            return self.closed, False
        want = ratio < (self.open_ if self.closed else self.close)
        if want == self.closed:
            self.since = None
        elif self.since is None:
            self.since = now
        elif now - self.since >= self.hold:
            self.closed, self.since = want, None
        return self.closed, True
