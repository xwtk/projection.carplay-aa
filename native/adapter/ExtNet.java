package epp;

import android.os.SystemProperties;
import java.net.Inet4Address;
import java.net.InetAddress;
import java.net.NetworkInterface;
import java.util.Enumeration;

/**
 * An external USB adapter as Android Auto's network. svc/extnet.sh sets the property while the adapter is the projection
 * network; its interface then stands in for wlan0 in both apps. Without it every answer is the factory's.
 */
public final class ExtNet {
    static final String PROP = "nemesis.projection.net", ADAPTER = "tether", OWN = "wlan0";

    private ExtNet() {}

    /** up, with an address the factory code would take; else null */
    private static NetworkInterface usable(String name) {
        try {
            NetworkInterface n = NetworkInterface.getByName(name);
            if (n == null || !n.isUp()) return null;
            for (Enumeration<InetAddress> e = n.getInetAddresses(); e.hasMoreElements();) {
                InetAddress a = e.nextElement();
                if (a instanceof Inet4Address && a.isSiteLocalAddress()) return n;
            }
        } catch (Exception e) {
            // gone while we looked
        }
        return null;
    }

    private static NetworkInterface adapter() {
        return ADAPTER.equals(SystemProperties.get(PROP)) ? usable(ADAPTER) : null;
    }

    /** the adapter is in use and ready for a phone */
    public static boolean on() {
        return adapter() != null;
    }

    /** the phone is to get this interface's address */
    public static boolean is(String name) {
        return (adapter() == null ? OWN : ADAPTER).equals(name);
    }

    /** the app remembers the first address it found: look again? Only when there is another one to find. */
    public static boolean stale(NetworkInterface n) {
        NetworkInterface now = adapter();
        if (now == null && ADAPTER.equals(n.getName())) now = usable(OWN);
        return now != null && !now.equals(n);
    }
}
