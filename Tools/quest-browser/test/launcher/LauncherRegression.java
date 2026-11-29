package dev.wizzard.launcherregression;

import android.app.Activity;
import android.app.Instrumentation;
import android.content.Intent;
import android.content.IntentFilter;
import android.os.Bundle;
import android.os.SystemClock;
import android.view.View;
import android.view.ViewGroup;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;
import java.io.*;
import java.net.InetSocketAddress;
import java.net.Socket;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.concurrent.atomic.AtomicReference;

public final class LauncherRegression extends Instrumentation {
    private static final String GAME = "com.wizzard.bellwake.webxr";
    private static final String ADDRESS = "127.0.0.1:38761";
    private final List<Intent> launches = Collections.synchronizedList(new ArrayList<Intent>());
    private ActivityMonitor browser;
    private Button open, stop;
    private TextView status;

    @Override public void onCreate(Bundle args) {
        super.onCreate(args);
        start();
    }

    private static void check(boolean condition, String reason) {
        if (!condition) throw new AssertionError(reason);
    }

    private static TextView findText(View view, String label) {
        if (view instanceof TextView && label.contentEquals(((TextView) view).getText()))
            return (TextView) view;
        if (view instanceof ViewGroup) {
            ViewGroup group = (ViewGroup) view;
            for (int i = 0; i < group.getChildCount(); i++) {
                TextView match = findText(group.getChildAt(i), label);
                if (match != null) return match;
            }
        }
        return null;
    }

    private String message() {
        AtomicReference<String> text = new AtomicReference<>();
        runOnMainSync(() -> text.set(status.getText().toString()));
        return text.get();
    }

    private boolean servesGame() {
        try (Socket socket = new Socket()) {
            socket.connect(new InetSocketAddress("127.0.0.1", 38761), 900);
            socket.setSoTimeout(1500);
            String head = "HEAD / HTTP/1.1\r\nHost: " + ADDRESS + "\r\nConnection: close\r\n\r\n";
            socket.getOutputStream().write(head.getBytes(StandardCharsets.US_ASCII));
            BufferedReader input = new BufferedReader(new InputStreamReader(socket.getInputStream(), StandardCharsets.US_ASCII));
            return "HTTP/1.1 200 OK".equals(input.readLine());
        } catch (IOException e) {
            return false;
        }
    }

    private void awaitHost(boolean running) {
        long deadline = SystemClock.uptimeMillis() + 15000;
        do {
            if (servesGame() == running) return;
            SystemClock.sleep(100);
        } while (SystemClock.uptimeMillis() < deadline);
        throw new AssertionError("Expected host running=" + running + ", launcher said " + message());
    }

    private void expectOpened(int count) {
        long deadline = SystemClock.uptimeMillis() + 22000;
        do {
            String label = message();
            if (label.startsWith("Could not") || label.startsWith("Install or")) throw new AssertionError(label);
            if (browser.getHits() == count && label.startsWith("Select Enter VR")) break;
            SystemClock.sleep(100);
        } while (SystemClock.uptimeMillis() < deadline);
        check(launches.size() == count && browser.getHits() == count,
                "Expected " + count + " browser opens, saw " + launches.size() + " at " + message());
        Intent intent = launches.get(count - 1);
        check("com.oculus.browser".equals(intent.getPackage()) && ("http://" + ADDRESS + "/").equals(intent.getDataString()),
                "Wrong browser destination " + intent);
        awaitHost(true);
    }

    private void expectStopped(int count) {
        awaitHost(false);
        // Pump the main queue so late ResultReceiver callbacks can betray a stale open.
        for (int i = 0; i < 14; i++) {
            waitForIdleSync();
            check(browser.getHits() == count && launches.size() == count, "Browser opened after Stop");
            check(message().startsWith("Game host stopped"), "Stop status changed to " + message());
            SystemClock.sleep(120);
        }
        check(!servesGame(), "Host restarted after Stop");
    }

    private void startLauncher() {
        // Capture the full outgoing intent, then block its dispatch so the launcher stays on screen.
        addMonitor(new ActivityMonitor() {
            @Override public ActivityResult onStartActivity(Intent intent) {
                if (Intent.ACTION_VIEW.equals(intent.getAction())) launches.add(new Intent(intent));
                return null;
            }
        });
        IntentFilter filter = new IntentFilter(Intent.ACTION_VIEW);
        filter.addDataScheme("http");
        browser = addMonitor(filter, new ActivityResult(Activity.RESULT_OK, null), true);

        Intent launcher = new Intent(Intent.ACTION_MAIN).setClassName(GAME, GAME + ".Launcher");
        launcher.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TASK);
        Activity page = startActivitySync(launcher);
        runOnMainSync(() -> {
            View decor = page.getWindow().getDecorView();
            open = (Button) findText(decor, "Open Bellwake");
            stop = (Button) findText(decor, "Stop game host");
            check(open != null && stop != null, "Missing Open or Stop button");
            LinearLayout layout = (LinearLayout) open.getParent();
            status = (TextView) layout.getChildAt(layout.indexOfChild(open) - 1);
        });
    }

    @Override public void onStart() {
        Bundle result = new Bundle();
        try {
            startLauncher();
            int expected = 1; // First launch opens automatically.
            expectOpened(expected);
            runOnMainSync(() -> stop.performClick());
            expectStopped(expected);

            // Both taps run before the main looper can deliver the host's ready callback.
            runOnMainSync(() -> {
                open.performClick();
                check(!open.isEnabled(), "Open was not pending");
                stop.performClick();
                check(open.isEnabled(), "Pending Open was not cancelled");
            });
            expectStopped(expected);
            runOnMainSync(() -> open.performClick());
            expectOpened(++expected);

            for (int i = 0; i < 12; i++) {
                runOnMainSync(() -> { stop.performClick(); open.performClick(); });
                expectOpened(++expected);
            }
            runOnMainSync(() -> { open.performClick(); stop.performClick(); open.performClick(); });
            expectOpened(++expected);
            runOnMainSync(() -> stop.performClick());
            expectStopped(expected);
            result.putString("summary", "PASS: " + expected + " browser launches, final host stopped");
            finish(Activity.RESULT_OK, result);
        } catch (Throwable t) {
            StringWriter trace = new StringWriter();
            t.printStackTrace(new PrintWriter(trace));
            result.putString("failure", trace.toString());
            finish(Activity.RESULT_CANCELED, result);
        }
    }
}
