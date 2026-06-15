class BlogApplicationError(Exception):
    """Base error for blog application failures."""


class BlogCategoryNotFoundError(BlogApplicationError):
    """Raised when a blog category cannot be found."""


class BlogTagNotFoundError(BlogApplicationError):
    """Raised when a blog tag cannot be found."""


class BlogPostNotFoundError(BlogApplicationError):
    """Raised when a blog post cannot be found."""


class InvalidBlogCategoryOperationError(BlogApplicationError):
    """Raised when a blog category operation violates business rules."""


class InvalidBlogTagOperationError(BlogApplicationError):
    """Raised when a blog tag operation violates business rules."""


class InvalidBlogPostOperationError(BlogApplicationError):
    """Raised when a blog post operation violates business rules."""


class DuplicateBlogCategorySlugError(BlogApplicationError):
    """Raised when blog category slug uniqueness is violated."""


class DuplicateBlogTagSlugError(BlogApplicationError):
    """Raised when blog tag slug uniqueness is violated."""


class DuplicateBlogPostSlugError(BlogApplicationError):
    """Raised when blog post slug uniqueness is violated."""


class CategoryReferenceNotFoundError(BlogApplicationError):
    """Raised when a referenced blog category does not exist."""


class TagReferenceNotFoundError(BlogApplicationError):
    """Raised when a referenced blog tag does not exist."""


class MediaReferenceNotFoundError(BlogApplicationError):
    """Raised when a referenced media asset does not exist."""


class TechnologyReferenceNotFoundError(BlogApplicationError):
    """Raised when a referenced technology does not exist."""


class RelatedBlogPostReferenceNotFoundError(BlogApplicationError):
    """Raised when a referenced related blog post does not exist."""
