#pragma once

#include "duckdb/common/string.hpp"

namespace duckdb {

struct BiblicalText {
	//! Folds upper and lower case, so that BEHOLD, Behold and behold are the same word
	static string NormalizeWord(const string &text);
};

} // namespace duckdb
