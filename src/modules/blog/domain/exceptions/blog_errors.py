class BlogDomainError(Exception):
    """Base error for blog domain failures."""


class InvalidBlogCategoryError(BlogDomainError):
    """Raised when blog category data violates domain rules."""


class DuplicateBlogCategorySlugError(BlogDomainError):
    """Raised when blog category slug uniqueness is violated."""


class BlogCategoryNotFoundError(BlogDomainError):
    """Raised when a blog category cannot be found."""


class InvalidBlogTagError(BlogDomainError):
    """Raised when blog tag data violates domain rules."""


class DuplicateBlogTagSlugError(BlogDomainError):
    """Raised when blog tag slug uniqueness is violated."""


class BlogTagNotFoundError(BlogDomainError):
    """Raised when a blog tag cannot be found."""


class InvalidBlogPostError(BlogDomainError):
    """Raised when blog post data violates domain rules."""


class BlogPostAlreadyDeletedError(BlogDomainError):
    """Raised when a deleted blog post is mutated."""


class DuplicateBlogPostSlugError(BlogDomainError):
    """Raised when blog post slug uniqueness is violated."""


class BlogPostNotFoundError(BlogDomainError):
    """Raised when a blog post cannot be found."""


class DuplicateBlogPostTechnologyError(BlogDomainError):
    """Raised when duplicate technology assignments are provided."""


class DuplicateBlogPostTagError(BlogDomainError):
    """Raised when duplicate tag assignments are provided."""


class DuplicateRelatedBlogPostError(BlogDomainError):
    """Raised when duplicate related blog post assignments are provided."""


class SelfRelatedBlogPostError(BlogDomainError):
    """Raised when a blog post references itself as related."""
