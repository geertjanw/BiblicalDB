#include "biblical_text.hpp"

#include "duckdb/common/string_util.hpp"

namespace duckdb {

string BiblicalText::NormalizeWord(const string &text) {
	return StringUtil::Lower(text);
}

} // namespace duckdb
