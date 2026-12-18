// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

// Scalar DXT encoders report every 4x4 block. Count all pixels, but check
// the UI clock only at batch boundaries and when crossing the final pixel.
constexpr bool ShouldReportTextureProgress( int current, int step, int total )
{
	constexpr int pixelsPerBatch = 4096;
	return current / pixelsPerBatch != ( current - step ) / pixelsPerBatch ||
		   ( current >= total && current - step < total );
}
