// SPDX-License-Identifier: GPL-3.0-or-later
#include "progress.h"

static_assert( !ShouldReportTextureProgress( 16, 16, 8192 ) );
static_assert( ShouldReportTextureProgress( 4096, 16, 8192 ) );
static_assert( ShouldReportTextureProgress( 4100, 20, 8192 ) );
static_assert( ShouldReportTextureProgress( 8192, 8192, 16384 ) );
static_assert( ShouldReportTextureProgress( 16, 16, 8 ) );
static_assert( ShouldReportTextureProgress( 4112, 16, 4112 ) );
static_assert( !ShouldReportTextureProgress( 4128, 16, 4112 ) );
