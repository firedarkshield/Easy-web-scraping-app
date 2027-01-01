# --------------- Page ---------------
class TimeoutPageError(Exception):
    pass

class LocatorNotFoundError(Exception):
    pass

class GlobalPageError(Exception):
    pass

class NoGoodUrlResponse(Exception):
    pass

class PageOrElementIsUndefined(Exception):
    pass