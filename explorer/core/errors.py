class FsError(Exception):
    """Base error untuk kesalahan domain sistem berkas."""


class DuplicateFolderName(FsError):
    """Folder Name Already Exist, Duplicate Name are Prohibited."""

    def __init__(self, message: str = "Folder Name Already Exist, Duplicate Name are Prohibited."):
        super().__init__(message)

class DuplicateFileName(FsError):
    """File Name Already Exist, Duplicate Name are Prohibited."""

    def __init__(self, message: str = "File Name Already Exist, Duplicate Name are Prohibited."):
        super().__init__(message)

class MissingDirectory(FsError):
    """Occure when directory didn't match"""

    def __init__(self, message: str = "Directory you're looking is missing"):
        super().__init__(message)

class DeleteFailure(FsError):
    """Occure when failed deleting directory or file"""

    def __init__(self, message: str = "The directory or file you're going to delete is not found"):
        super().__init__(message)

class NotADirError(FsError):
    """Diharapkan folder, tetapi bukan folder."""

    def __init__(self, message: str = "Input yand diperikan bukan folder"):
        super().__init__(message)

class IsADirError(FsError):
    """Operasi tidak diizinkan pada folder."""

    def __init__(self, message: str = "Operasi tidak diizinkan pada folder"):
        super().__init__(message)

class InvalidNameError(FsError):
    """Nama entitas tidak valid."""

    def __init__(self, message: str = "Nama tidak valid"):
        super().__init__(message)

class InvalidArgumentError(FsError):
    """Argumen atau format input tidak valid."""

    def __init__(self, message: str = "Error argumen"):
        super().__init__(message)

class LinkLoopError(FsError):
    """Terlalu banyak lompatan symlink atau terdeteksi loop."""

    def __init__(self, message: str = "Too much loop on symlink"):
        super().__init__(message)

class PathNotFoundError(FsError):
    """Path yang dicari tidak ada."""

    def __init__(self, message: str = "Path tidak ditemukan"):
        super().__init__(message)