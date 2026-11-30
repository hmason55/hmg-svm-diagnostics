package gen5w.svm.diagnostics;

import android.os.SystemClock;
import hmgapi.client.HmgApi;
import java.io.IOException;
import java.util.Collections;
import java.util.Map;
import java.util.regex.Pattern;
import org.json.JSONObject;

final class VehicleReadings {
    private static final int MAX_QUERY_MS = 700;
    private static final int MAX_PARK_AGE_MS = 1500;
    private static final Pattern DECIMAL = Pattern.compile("-?[0-9]{1,12}(?:\\.[0-9]{1,12})?");
    private static final String[] PARK = {"speed", "gear.park", "moving"};
    private static final String[] ALL = {"speed", "gear.park", "moving", "steering.angle", "odometer"};

    final String status;
    final long bootStartMs;
    final long bootEndMs;
    final long wallTimeMs;
    final Double speed;
    final Boolean park;
    final Boolean moving;
    final Double steering;
    final Double odometer;

    static VehicleReadings read(boolean session) {
        long start = SystemClock.elapsedRealtime();
        Map<String, String> values = null;
        try {
            values = HmgApi.connect().timeout(MAX_QUERY_MS).vehicle(session ? ALL : PARK);
        } catch (IOException | SecurityException unavailable) {
            // Missing daemon, denied access, or a timed-out request all fail closed.
        }
        return new VehicleReadings(values, start, SystemClock.elapsedRealtime(), System.currentTimeMillis());
    }

    VehicleReadings(Map<String, String> values, long start, long end, long wallTimeMs) {
        bootStartMs = start;
        bootEndMs = end;
        this.wallTimeMs = wallTimeMs;
        status = end < start || end - start >= MAX_QUERY_MS ? "stale" : values == null ? "unavailable" : "received";
        if (!"received".equals(status)) values = Collections.emptyMap();
        speed = number(values.get("speed"), true);
        park = flag(values.get("gear.park"));
        moving = flag(values.get("moving"));
        steering = number(values.get("steering.angle"), false);
        odometer = number(values.get("odometer"), true);
    }

    boolean parked(long now) {
        return now >= bootEndMs && now - bootStartMs < MAX_PARK_AGE_MS
                && Boolean.TRUE.equals(park) && Boolean.FALSE.equals(moving)
                && speed != null && speed == 0.0;
    }

    JSONObject toJson(long sessionStart) {
        return Observations.json("source", "hmgapi", "status", status, "wallTimeMs", wallTimeMs,
                "elapsedMs", Math.max(0, bootEndMs - sessionStart), "requestDurationMs", bootEndMs - bootStartMs,
                "speed", nullable(speed), "gear.park", nullable(park), "moving", nullable(moving),
                "steering.angle", nullable(steering), "odometer", nullable(odometer));
    }

    private static Object nullable(Object value) {
        return value == null ? JSONObject.NULL : value;
    }

    private static Boolean flag(String value) {
        if ("0".equals(value)) return false;
        if ("1".equals(value)) return true;
        return null;
    }

    private static Double number(String value, boolean nonnegative) {
        if (value == null || !DECIMAL.matcher(value).matches()) return null;
        double number = Double.parseDouble(value);
        return Double.isInfinite(number) || (nonnegative && number < 0) ? null : number;
    }
}
