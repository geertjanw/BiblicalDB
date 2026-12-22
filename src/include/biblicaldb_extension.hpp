#pragma once

#include "duckdb.hpp"

namespace duckdb {

class BiblicaldbExtension : public Extension {
public:
	void Load(ExtensionLoader &loader) override;
	std::string Name() override;
	std::string Version() const override;
};

} // namespace duckdb
