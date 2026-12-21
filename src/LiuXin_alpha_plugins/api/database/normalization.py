"""
Name the choices for each rule that a database column can have.
"""

__stability__ = "stable"

from enum import Enum


class ColumnSemanticRole(str, Enum):
    """
    Classify a value by its application meaning.

    Members are string-valued policy labels. The enum itself performs no normalization,
    merge or validation operation on column data.

    Example:
        >>> ColumnSemanticRole("title") is ColumnSemanticRole.TITLE
        True
    """

    MACHINE_VALUE = "machine_value"
    IDENTIFIER = "identifier"
    RELATIONSHIP_KEY = "relationship_key"
    CODE = "code"
    BOOLEAN = "boolean"
    NUMBER = "number"
    ORDERING = "ordering"
    DATE_TIME = "date_time"
    LOCATOR = "locator"
    STRUCTURED_DATA = "structured_data"
    HASH = "hash"
    NORMALIZED_KEY = "normalized_key"
    PROVENANCE = "provenance"
    SCRATCH = "scratch"
    DISPLAY_NAME = "display_name"
    TITLE = "title"
    LABEL = "label"
    SORT_KEY = "sort_key"
    TAXONOMY_TERM = "taxonomy_term"
    VERBATIM_TEXT = "verbatim_text"
    RESOURCE_NAME = "resource_name"


class ColumnNormalizationProfile(str, Enum):
    """
    Name the normalization policy used before value comparison.

    Members are string-valued policy labels. The enum itself performs no normalization,
    merge or validation operation on column data.

    Example:
        >>> ColumnNormalizationProfile(
        ...     "unicode_nfc"
        ... ) is ColumnNormalizationProfile.UNICODE_NFC
        True
    """

    NONE = "none"
    UNICODE_NFC = "unicode_nfc"
    UNICODE_NFC_TRIM_CASEFOLD = "unicode_nfc_trim_casefold"
    UNICODE_NFKC_WHITESPACE_CASEFOLD = "unicode_nfkc_whitespace_casefold"
    TAG_SEARCH_TERM = "tag_search_term"
    TITLE_SEARCH_TERM = "title_search_term"


class ColumnEmptyValuePolicy(str, Enum):
    """
    Describe how missing or blank values are treated by a value policy.

    Members are string-valued policy labels. The enum itself performs no normalization,
    merge or validation operation on column data.

    Example:
        >>> ColumnEmptyValuePolicy(
        ...     "null_or_blank_is_missing"
        ... ) is ColumnEmptyValuePolicy.NULL_OR_BLANK_IS_MISSING
        True
    """

    NULL_IS_MISSING = "null_is_missing"
    NULL_OR_BLANK_IS_MISSING = "null_or_blank_is_missing"
    PRESERVE = "preserve"


class ColumnMergePolicy(str, Enum):
    """
    Name the policy for combining an incoming and existing value.

    Members are string-valued policy labels. The enum itself performs no normalization,
    merge or validation operation on column data.

    Example:
        >>> ColumnMergePolicy(
        ...     "preserve_existing"
        ... ) is ColumnMergePolicy.PRESERVE_EXISTING
        True
    """

    REPLACE = "replace"
    SET_UNION = "set_union"
    APPEND = "append"
    PRESERVE_EXISTING = "preserve_existing"


class ColumnValidationProfile(str, Enum):
    """
    Name the semantic validation policy assigned to a value.

    Members are string-valued policy labels. The enum itself performs no normalization,
    merge or validation operation on column data.

    Example:
        >>> ColumnValidationProfile("identifier") is ColumnValidationProfile.IDENTIFIER
        True
    """

    NONE = "none"
    IDENTIFIER = "identifier"
    CODE = "code"
    BOOLEAN = "boolean"
    NUMBER = "number"
    DATE_TIME = "date_time"
    LOCATOR = "locator"
    JSON = "json"
    HASH = "hash"
    NORMALIZED_KEY = "normalized_key"
    DISPLAY_TEXT = "display_text"
    TAXONOMY_TERM = "taxonomy_term"
    VERBATIM_TEXT = "verbatim_text"
    RESOURCE_NAME = "resource_name"
