#include "biblicaldb_extension.hpp"

#include "biblical_dialect.hpp"
#include "duckdb/main/config.hpp"
#include "duckdb/main/extension/extension_loader.hpp"

namespace duckdb {

static void LoadInternal(ExtensionLoader &loader) {
	auto &config = DBConfig::GetConfig(loader.GetDatabaseInstance());
	DialectExtension::Register(config, make_shared_ptr<BiblicalDialect>());
}

void BiblicaldbExtension::Load(ExtensionLoader &loader) {
	LoadInternal(loader);
}

std::string BiblicaldbExtension::Name() {
	return "biblicaldb";
}

std::string BiblicaldbExtension::Version() const {
#ifdef EXT_VERSION_BIBLICALDB
	return EXT_VERSION_BIBLICALDB;
#else
	return "";
#endif
}

} // namespace duckdb

extern "C" {

DUCKDB_CPP_EXTENSION_ENTRY(biblicaldb, loader) {
	duckdb::LoadInternal(loader);
}
}
