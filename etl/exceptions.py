class ETLError(Exception):
    pass


class ExtractError(ETLError):
    pass


class DataQualityError(ETLError):
    pass


class LoadError(ETLError):
    pass
