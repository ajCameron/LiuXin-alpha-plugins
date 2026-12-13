"""Public authoring contracts. Importing performs no discovery or assembly."""

__stability__ = "stable"

from LiuXin_alpha_plugins.api.database.backend_capabilities import (
    BackendCapabilities,
    BackendFeature,
)
from LiuXin_alpha_plugins.api.database.column_types import (
    ColumnOptions,
    ColumnOptionValue,
)
from LiuXin_alpha_plugins.api.database.columns import (
    ColumnMetadata,
    freeze_column_options,
)
from LiuXin_alpha_plugins.api.database.driver.driver_api import (
    ConnectionT,
    DatabaseDriverAPI,
)
from LiuXin_alpha_plugins.api.database.driver_types import (
    QueryConnection,
    QueryCursor,
    RowPage,
    RowSQLConnection,
    SQLConnection,
    SQLCursor,
    SQLDescription,
    SQLDescriptionColumn,
    SQLExecuteManyOperation,
    SQLExecuteOperation,
    SQLGetOperation,
    SQLiteFunctionConnection,
    SQLParameters,
    SQLRow,
)
from LiuXin_alpha_plugins.api.database.errors import (
    DatabaseDriverError,
    DatabaseIntegrityError,
    LiuXinDatabaseException,
    LiuXinException,
)
from LiuXin_alpha_plugins.api.database.identities import NormalizedIdentitySpec
from LiuXin_alpha_plugins.api.database.indexes import QueryIndexReport
from LiuXin_alpha_plugins.api.database.macro_types import (
    LINK_TYPE_UNSET,
    CanonicalIdentity,
    LegacyLinkData,
    LinkedTableRow,
    LinkRow,
    LinkValue,
    NormalizedIdentityCollision,
    NormalizedIdentityMigrationReport,
    UnreferencedRowsSpec,
    UnsetLinkType,
)
from LiuXin_alpha_plugins.api.database.macros_api import MacrosAPI
from LiuXin_alpha_plugins.api.database.normalization import (
    ColumnEmptyValuePolicy,
    ColumnMergePolicy,
    ColumnNormalizationProfile,
    ColumnSemanticRole,
    ColumnValidationProfile,
)
from LiuXin_alpha_plugins.api.database.portable_macros_api import (
    DatabaseMacrosAPI,
    PortableMacrosAPI,
)
from LiuXin_alpha_plugins.api.database.query_types import (
    BooleanMatch,
    ComparisonMatch,
    CountMatch,
    ForeignMatch,
    IdentifierMatch,
    LinkedMatch,
    MissingSearchReference,
    ProvidedMatch,
    RowPredicate,
    SearchIndex,
    TextMatch,
    ValueMatch,
)
from LiuXin_alpha_plugins.api.database.registration import DriverRegistration
from LiuXin_alpha_plugins.api.database.repair_types import (
    PhysicalReference,
    repair_json_scalar,
)
from LiuXin_alpha_plugins.api.database.schema import (
    LinkCapabilities,
    LinkCardinality,
    LinkKind,
    PhysicalTableSpec,
    RelationKind,
    StorageColumnSpec,
    StorageForeignKeySpec,
    StorageIndexSpec,
    StorageLinkSpec,
    StorageSchemaSpec,
    StorageTableSpec,
    build_row_dataclass_for_table,
)

__all__ = [
    "BackendCapabilities",
    "BackendFeature",
    "BooleanMatch",
    "CanonicalIdentity",
    "ColumnEmptyValuePolicy",
    "ColumnMergePolicy",
    "ColumnMetadata",
    "ColumnNormalizationProfile",
    "ColumnOptions",
    "ColumnOptionValue",
    "ColumnSemanticRole",
    "ColumnValidationProfile",
    "ComparisonMatch",
    "ConnectionT",
    "CountMatch",
    "DatabaseDriverAPI",
    "DatabaseDriverError",
    "DatabaseIntegrityError",
    "DatabaseMacrosAPI",
    "DriverRegistration",
    "ForeignMatch",
    "IdentifierMatch",
    "LINK_TYPE_UNSET",
    "LegacyLinkData",
    "LinkCapabilities",
    "LinkCardinality",
    "LinkKind",
    "LinkRow",
    "LinkValue",
    "LinkedMatch",
    "LinkedTableRow",
    "LiuXinDatabaseException",
    "LiuXinException",
    "MacrosAPI",
    "MissingSearchReference",
    "NormalizedIdentityCollision",
    "NormalizedIdentityMigrationReport",
    "NormalizedIdentitySpec",
    "PhysicalReference",
    "PhysicalTableSpec",
    "PortableMacrosAPI",
    "ProvidedMatch",
    "QueryConnection",
    "QueryCursor",
    "QueryIndexReport",
    "RelationKind",
    "RowPage",
    "RowPredicate",
    "RowSQLConnection",
    "SQLConnection",
    "SQLCursor",
    "SQLDescription",
    "SQLDescriptionColumn",
    "SQLExecuteManyOperation",
    "SQLExecuteOperation",
    "SQLGetOperation",
    "SQLParameters",
    "SQLRow",
    "SQLiteFunctionConnection",
    "SearchIndex",
    "StorageColumnSpec",
    "StorageForeignKeySpec",
    "StorageIndexSpec",
    "StorageLinkSpec",
    "StorageSchemaSpec",
    "StorageTableSpec",
    "TextMatch",
    "UnreferencedRowsSpec",
    "UnsetLinkType",
    "ValueMatch",
    "build_row_dataclass_for_table",
    "freeze_column_options",
    "repair_json_scalar",
]
