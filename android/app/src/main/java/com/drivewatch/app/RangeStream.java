package com.drivewatch.app;

import java.io.FilterInputStream;
import java.io.IOException;
import java.io.InputStream;

// The body of a ranged answer ("bytes=5000000-") handed to the WebView. For intercepted requests the WebView expects the
// WHOLE file and skips to the start of the range by itself. Drive has already done that, so without this class it would
// skip twice, and every jump (or joining in the middle) failed. So: say how big the whole file is when it asks (its
// first available() call, which it uses to check the range), and only pretend to skip.
final class RangeStream extends FilterInputStream {
    private final int whole;
    private long pretend;
    private boolean asked;

    // start: where this body begins in the file; total: size of the whole file (0 or less if unknown)
    RangeStream(InputStream in, long start, long total) {
        super(in);
        pretend = Math.max(0, start);
        whole = total > 0 && total <= Integer.MAX_VALUE ? (int) total : 0; // 0 = "unknown": the WebView then doesn't check
    }

    @Override public int available() {
        if (!asked) { asked = true; return whole; }
        return 64 * 1024; // how much it reads at a time (2 KB if this were 0)
    }

    @Override public long skip(long n) throws IOException {
        if (pretend <= 0) return super.skip(n);
        long s = Math.min(Math.min(n, pretend), 1L << 30);
        pretend -= s;
        return s;
    }
}
