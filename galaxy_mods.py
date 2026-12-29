import pathlib
J = pathlib.Path("app_pojavlauncher/src/main/java/net/kdt/pojavlaunch")

(J / "GalaxyBrowser.java").write_text('''package net.kdt.pojavlaunch;

import android.app.Activity;
import android.net.Uri;
import android.widget.*;
import androidx.appcompat.app.AlertDialog;
import org.json.*;
import java.io.*;
import java.net.*;
import java.util.*;
import net.kdt.pojavlaunch.value.launcherprofiles.*;

public class GalaxyBrowser {
    private static final String API = "https://api.modrinth.com/v2/";
    private static final String[] NAMES = {"Mods", "Resource packs", "Shaders"};
    private static final String[] TYPES = {"mod", "resourcepack", "shader"};
    private static final String[] DIRS = {"mods", "resourcepacks", "shaderpacks"};

    private static class Target { String version; String loader; File dir; }

    public static void open(Activity a) {
        new AlertDialog.Builder(a).setTitle("Download")
                .setItems(NAMES, (d, type) -> askSearch(a, type)).show();
    }

    private static void askSearch(Activity a, int type) {
        EditText input = new EditText(a);
        input.setHint("Search, or leave empty for popular");
        input.setSingleLine(true);
        new AlertDialog.Builder(a).setTitle(NAMES[type]).setView(input)
                .setPositiveButton("Search", (d, w) -> search(a, type, input.getText().toString())).show();
    }

    private static Target target() throws Exception {
        MinecraftProfile p = LauncherProfiles.getCurrentProfile();
        if (p == null || p.lastVersionId == null) throw new IOException("Choose a version first");
        String id = p.lastVersionId;
        Target t = new Target();
        t.version = id;
        File json = new File(Tools.DIR_HOME_VERSION, id + "/" + id + ".json");
        if (json.exists()) t.version = new JSONObject(Tools.read(json.getAbsolutePath())).optString("inheritsFrom", id);
        String low = id.toLowerCase(Locale.ROOT);
        for (String l : new String[]{"neoforge", "fabric", "quilt", "forge"}) {
            if (low.contains(l)) { t.loader = l; break; }
        }
        t.dir = Tools.getGameDirPath(p);
        return t;
    }

    private static InputStream stream(String url) throws IOException {
        HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
        c.setRequestProperty("User-Agent", "GalaxyLauncher");
        c.setConnectTimeout(15000);
        c.setReadTimeout(30000);
        return c.getInputStream();
    }

    private static String text(String url) throws IOException {
        try (InputStream in = stream(url); ByteArrayOutputStream out = new ByteArrayOutputStream()) {
            byte[] b = new byte[16384];
            for (int n; (n = in.read(b)) != -1; ) out.write(b, 0, n);
            return out.toString("UTF-8");
        }
    }

    private static void toast(Activity a, String message) {
        a.runOnUiThread(() -> Toast.makeText(a, message, Toast.LENGTH_LONG).show());
    }

    private static void search(Activity a, int type, String query) {
        toast(a, "Searching...");
        PojavApplication.sExecutorService.execute(() -> {
            try {
                Target t = target();
                if (type == 0 && t.loader == null) {
                    toast(a, "Mods need a Fabric, Forge, NeoForge or Quilt version");
                    return;
                }
                String facets = "[[\\"project_type:" + TYPES[type] + "\\"],[\\"versions:" + t.version + "\\"]"
                        + (type == 0 ? ",[\\"categories:" + t.loader + "\\"]" : "") + "]";
                JSONArray hits = new JSONObject(text(API + "search?limit=30&query=" + Uri.encode(query)
                        + "&facets=" + Uri.encode(facets))).getJSONArray("hits");
                String[] titles = new String[hits.length()];
                String[] ids = new String[hits.length()];
                for (int i = 0; i < hits.length(); i++) {
                    titles[i] = hits.getJSONObject(i).getString("title");
                    ids[i] = hits.getJSONObject(i).getString("project_id");
                }
                if (hits.length() == 0) { toast(a, "Nothing found for " + t.version); return; }
                a.runOnUiThread(() -> new AlertDialog.Builder(a)
                        .setTitle(NAMES[type] + " for " + t.version)
                        .setItems(titles, (d, i) -> {
                            toast(a, "Downloading " + titles[i]);
                            PojavApplication.sExecutorService.execute(() -> {
                                try {
                                    install(t, type, ids[i], new HashSet<>());
                                    toast(a, titles[i] + " installed");
                                } catch (Exception e) {
                                    toast(a, "Download failed: " + e.getMessage());
                                }
                            });
                        }).show());
            } catch (Exception e) {
                toast(a, "Search failed: " + e.getMessage());
            }
        });
    }

    private static void install(Target t, int type, String project, Set<String> done) throws Exception {
        if (!done.add(project)) return;
        String url = API + "project/" + project + "/version?game_versions=" + Uri.encode("[\\"" + t.version + "\\"]");
        if (type == 0) url += "&loaders=" + Uri.encode("[\\"" + t.loader + "\\"]");
        JSONArray versions = new JSONArray(text(url));
        if (versions.length() == 0) throw new IOException("No file for " + t.version);
        JSONObject version = versions.getJSONObject(0);
        JSONArray files = version.getJSONArray("files");
        JSONObject file = files.getJSONObject(0);
        for (int i = 0; i < files.length(); i++) {
            if (files.getJSONObject(i).optBoolean("primary")) file = files.getJSONObject(i);
        }
        File folder = new File(t.dir, DIRS[type]);
        if (!folder.isDirectory() && !folder.mkdirs()) throw new IOException("Cannot create folder");
        File out = new File(folder, new File(file.getString("filename")).getName());
        File temp = new File(folder, out.getName() + ".part");
        try (InputStream in = stream(file.getString("url")); OutputStream os = new FileOutputStream(temp)) {
            byte[] b = new byte[65536];
            for (int n; (n = in.read(b)) != -1; ) os.write(b, 0, n);
        }
        if (!temp.renameTo(out)) throw new IOException("Cannot save file");
        JSONArray needs = version.optJSONArray("dependencies");
        for (int i = 0; type == 0 && needs != null && i < needs.length(); i++) {
            JSONObject dep = needs.getJSONObject(i);
            if ("required".equals(dep.optString("dependency_type")) && !dep.isNull("project_id")) {
                install(t, type, dep.getString("project_id"), done);
            }
        }
    }
}
''')

def sub(p, old, new):
    s = p.read_text()
    if new in s: return
    assert old in s, "Code not found in " + p.name
    p.write_text(s.replace(old, new, 1))

M = J / "fragments/MainMenuFragment.java"
sub(M, "        mCustomControlButton.setOnClickListener", """        // Galaxy style: glowing rounded cards
        for (Button b : new Button[]{mNewsButton, mDiscordButton, mCustomControlButton,
                mInstallJarButton, mShareLogsButton, mOpenDirectoryButton}) {
            float dp = getResources().getDisplayMetrics().density;
            android.graphics.drawable.GradientDrawable card = new android.graphics.drawable.GradientDrawable(
                    android.graphics.drawable.GradientDrawable.Orientation.LEFT_RIGHT,
                    new int[]{0xCC2A1458, 0x8815254F});
            card.setCornerRadius(16 * dp);
            card.setStroke((int) dp, 0xAAA78BFA);
            int l = b.getPaddingLeft(), t = b.getPaddingTop(), r = b.getPaddingRight(), bt = b.getPaddingBottom();
            b.setBackground(new android.graphics.drawable.InsetDrawable(card, (int) (6 * dp), (int) (4 * dp), (int) (6 * dp), (int) (4 * dp)));
            b.setPadding(l, t, r, bt);
        }
        mDiscordButton.setText("Mods & Packs");
        android.graphics.drawable.Drawable[] icons = mDiscordButton.getCompoundDrawablesRelative();
        if (icons[0] != null) {
            android.graphics.drawable.Drawable add = androidx.core.content.ContextCompat.getDrawable(requireContext(), android.R.drawable.ic_menu_add);
            add.setBounds(icons[0].getBounds());
            mDiscordButton.setCompoundDrawablesRelative(add, null, null, null);
        }

        mCustomControlButton.setOnClickListener""")
sub(M, "mDiscordButton.setOnClickListener(v -> Tools.openURL(requireActivity(), getString(R.string.discord_invite)));",
       "mDiscordButton.setOnClickListener(v -> net.kdt.pojavlaunch.GalaxyBrowser.open(requireActivity()));")

L = J / "LauncherActivity.java"
sub(L, "else view.setImageResource(R.drawable.galaxy_background);",
       "else view.setImageResource(R.drawable.galaxy_background);\n        view.setColorFilter(0x55000000, android.graphics.PorterDuff.Mode.SRC_ATOP);")
print("Done")
