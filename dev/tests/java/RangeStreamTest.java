package com.drivewatch.app;

import java.io.*;
import java.util.Arrays;

// Does what the WebView does with an intercepted body (chromium: input_stream_reader.cc Seek + ReadRawData).
// javac -d /tmp/rs android/app/src/main/java/com/drivewatch/app/RangeStream.java dev/tests/java/RangeStreamTest.java && java -cp /tmp/rs com.drivewatch.app.RangeStreamTest
public class RangeStreamTest {
    static byte[] webview(InputStream in, long first, long[] size) throws IOException {
        int avail = in.available(); size[0] = 0;
        if (avail > 0) { if (first >= avail) return null; size[0] = avail - first; }
        for (long left = first; left > 0; ) { int s = (int) in.skip(left); if (s <= 0) return null; left -= s; }
        ByteArrayOutputStream o = new ByteArrayOutputStream(); byte[] b = new byte[65536];
        for (;;) { int a = in.available(), n = in.read(b, 0, a > 1 ? Math.min(a, b.length) : 2048); if (n <= 0) break; o.write(b, 0, n); }
        return o.toByteArray();
    }
    static boolean ok = true;
    static void check(String n, boolean c) { System.out.println((c ? "PASS " : "FAIL ") + n); ok &= c; }
    // a network stream: available() is small
    static InputStream net(byte[] f, int from) { return new ByteArrayInputStream(f, from, f.length - from) { @Override public synchronized int available() { return Math.min(1000, super.available()); } }; }
    public static void main(String[] a) throws IOException {
        byte[] f = new byte[3_000_000]; new java.util.Random(1).nextBytes(f); long[] sz = new long[1];
        byte[] old = webview(net(f, 2_000_000), 2_000_000, sz);
        check("without RangeStream a jump fails (the bug)", old == null || !Arrays.equals(old, Arrays.copyOfRange(f, 2_000_000, f.length)));
        for (int s : new int[]{0, 1, 2_000_000, f.length - 1}) {
            byte[] r = webview(new RangeStream(net(f, s), s, f.length), s, sz);
            check("from byte " + s, r != null && Arrays.equals(r, Arrays.copyOfRange(f, s, f.length)) && sz[0] == f.length - s);
        }
        byte[] big = webview(new RangeStream(net(f, 0), 5_000_000_000L, 6_000_000_000L), 5_000_000_000L, sz);
        check("5 GB into a 6 GB film", big != null && Arrays.equals(big, f));
        System.out.println(ok ? "ALL PASS" : "SOME FAILED");
    }
}
