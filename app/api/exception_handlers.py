from app.exceptions.exceptions import (
    CannotDeleteAdminError,
    EmployeeAlreadyExistsError,
    FileTooLarge,
    InvalidImageType,
    InvalidSectorError,
    InvalidSectorSubsidiaryError,
    InvalidShiftError,
    InvalidSubsidiaryError,
    NullValueNotAllowedError,
    SectorAlreadyExistsError,
    SectorHasEmployeesError,
    SectorHasSubsidiariesError,
    SubsidiaryHasSectorsError,
)
from fastapi.responses import JSONResponse
from fastapi import Request


def register_exception_handlers(app):

    @app.exception_handler(InvalidSubsidiaryError)
    async def invalid_subsidiary_handler(request: Request, exc: InvalidSubsidiaryError):
        return JSONResponse(
            status_code=400,
            content={"detail": "Invalid subsidiary"},
        )

    @app.exception_handler(SectorAlreadyExistsError)
    async def sector_exists_handler(request: Request, exc: SectorAlreadyExistsError):
        return JSONResponse(
            status_code=409,
            content={"detail": "Sector already exists"},
        )

    @app.exception_handler(SubsidiaryHasSectorsError)
    async def subsidiary_has_sectors_handler(
        request: Request, exc: SubsidiaryHasSectorsError
    ):
        return JSONResponse(
            status_code=409,
            content={
                "detail": "Subsidiary has sectors",
                "sectors_count": exc.sectors_count,
            },
        )

    @app.exception_handler(SectorHasEmployeesError)
    async def sector_has_employees_handler(
        request: Request, exc: SectorHasEmployeesError
    ):
        return JSONResponse(
            status_code=409,
            content={
                "detail": "Sector has employees",
                "employees_count": exc.employees_count,
            },
        )

    @app.exception_handler(SectorHasSubsidiariesError)
    async def sector_has_subsidiaries_handler(
        request: Request, exc: SectorHasSubsidiariesError
    ):
        return JSONResponse(
            status_code=422,
            content={"detail": "Sector has subsidiaries"},
        )

    @app.exception_handler(InvalidSectorError)
    async def invalid_sector_handler(request: Request, exc: InvalidSectorError):
        return JSONResponse(
            status_code=400,
            content={"detail": "Invalid sector"},
        )

    @app.exception_handler(EmployeeAlreadyExistsError)
    async def employee_exists_handler(
        request: Request, exc: EmployeeAlreadyExistsError
    ):
        return JSONResponse(
            status_code=409,
            content={"detail": "Employee already exists"},
        )

    @app.exception_handler(CannotDeleteAdminError)
    async def cannot_delete_admin_handler(
        request: Request, exc: CannotDeleteAdminError
    ):
        return JSONResponse(
            status_code=409,
            content={"detail": "Admin user cannot be deleted"},
        )

    @app.exception_handler(InvalidShiftError)
    async def shift_exists_handler(request: Request, exc: InvalidShiftError):
        return JSONResponse(
            status_code=409,
            content={"detail": "Invalid shift"},
        )

    @app.exception_handler(NullValueNotAllowedError)
    async def null_value_handler(request: Request, exc: NullValueNotAllowedError):
        return JSONResponse(
            status_code=422,
            content={"detail": f"{exc.field} cannot be null"},
        )

    @app.exception_handler(InvalidSectorSubsidiaryError)
    async def invalid_sector_subsidiary_handler(
        request: Request, exc: InvalidSectorSubsidiaryError
    ):
        return JSONResponse(
            status_code=422,
            content={"detail": "Sector does not exist for the selected subsidiary"},
        )

    @app.exception_handler(InvalidImageType)
    async def invalid_image_type_handler(request: Request, exc: InvalidImageType):
        return JSONResponse(
            status_code=422,
            content={"detail": "Only jpg, png, and webp images are allowed"},
        )

    @app.exception_handler(FileTooLarge)
    async def file_too_large_handler(request: Request, exc: FileTooLarge):
        return JSONResponse(
            status_code=422,
            content={"detail": "File is too large"},
        )
