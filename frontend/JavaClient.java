import java.io.*;
import java.net.*;
import java.awt.*;
import java.awt.event.InputEvent;
public class JavaClient {
    public static void main(String[] args) {
        final String HOST = "localhost";
        final int PORT = 9999;

        try (Socket socket = new Socket(HOST, PORT);
             BufferedReader reader = new BufferedReader(new InputStreamReader(socket.getInputStream()))
        ) {
            System.out.println("✅ Connected to Python backend at " + HOST + ":" + PORT);

            Robot robot = null;
            try {
                robot = new Robot(); // for optional system actions
            } catch (AWTException e) {
                System.out.println("⚠️ Robot not available: " + e.getMessage());
            }

            String line;
            while ((line = reader.readLine()) != null) {
                System.out.println("🎯 Received: " + line);

                if (line.equalsIgnoreCase("CLICK")) {
                    System.out.println("🖱️ Triggering click via Robot (if available).");
                    if (robot != null) {
                        robot.mousePress(InputEvent.BUTTON1_DOWN_MASK);
                        robot.mouseRelease(InputEvent.BUTTON1_DOWN_MASK);
                    }
                } else if (line.equalsIgnoreCase("MOVE")) {
                    // Optionally move mouse or update UI.
                    // Example: do nothing or update a Swing label.
                } else if (line.equalsIgnoreCase("EXIT")) {
                    System.out.println("❌ Received EXIT. Closing.");
                    break;
                }
            }

        } catch (IOException e) {
            System.err.println("Connection error: " + e.getMessage());
            e.printStackTrace();
        }
    }
}
