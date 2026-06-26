class InvalidSubsidiaryError(Exception):
    pass


class InvalidSectorError(Exception):
    pass


class InvalidSectorSubsidiaryError(Exception):
    pass


class SectorAlreadyExistsError(Exception):
    pass


class SubsidiaryHasSectorsError(Exception):
    def __init__(self, sectors_count: int):
        self.sectors_count = sectors_count
        super().__init__(sectors_count)


class SectorHasEmployeesError(Exception):
    def __init__(self, employees_count: int):
        self.employees_count = employees_count
        super().__init__(employees_count)


class SectorHasSubsidiariesError(Exception):
    pass


class SectorSubsidiaryRelationNotFoundError(Exception):
    pass


class EmployeeAlreadyExistsError(Exception):
    pass


class CannotDeleteAdminError(Exception):
    pass


class InvalidShiftError(Exception):
    pass


class NullValueNotAllowedError(Exception):
    def __init__(self, field: str):
        self.field = field
        super().__init__(field)


class InvalidImageType(Exception):
    pass


class FileTooLarge(Exception):
    pass
