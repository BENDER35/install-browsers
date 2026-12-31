package com.bender.certbrowser;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.provider.Settings;
import android.security.KeyChain;
import android.view.View;
import android.widget.Button;
import android.widget.CheckBox;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Toast;
import android.widget.ScrollView;

import java.util.ArrayList;

public class MainActivity extends Activity {

    private static final int REQ_PICK_CERT = 1001;
    private TextView status;
    private CheckBox cbChrome, cbFirefox, cbEdge, cbBrave, cbChromium;
    private LinearLayout installPanel;
    private LinearLayout certPanel;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        status = findViewById(R.id.statusText);
        cbChrome = findViewById(R.id.cbChrome);
        cbFirefox = findViewById(R.id.cbFirefox);
        cbEdge = findViewById(R.id.cbEdge);
        cbBrave = findViewById(R.id.cbBrave);
        cbChromium = findViewById(R.id.cbChromium);
        installPanel = findViewById(R.id.installPanel);
        certPanel = findViewById(R.id.certPanel);

        Button btnInstallSelected = findViewById(R.id.btnInstallSelected);
        Button btnNone = findViewById(R.id.btnNone);
        Button btnCertAll = findViewById(R.id.btnCertAll);
        Button btnCertInstalled = findViewById(R.id.btnCertInstalled);
        Button btnCertPick = findViewById(R.id.btnCertPick);
        Button btnOpenSecurity = findViewById(R.id.btnOpenSecurity);

        btnInstallSelected.setOnClickListener(v -> installSelected());
        btnNone.setOnClickListener(v -> showCertPanel());
        btnCertAll.setOnClickListener(v -> installCertAll());
        btnCertInstalled.setOnClickListener(v -> installCertInstalled());
        btnCertPick.setOnClickListener(v -> pickCertFile());
        btnOpenSecurity.setOnClickListener(v -> openSecuritySettings());

        // Start with install panel visible, cert panel hidden until needed
        certPanel.setVisibility(View.GONE);
        status.setText("Selecciona los navegadores a instalar o pulsa 'Ninguno' para ir a firma digital.");
    }

    private void installSelected() {
        ArrayList<String> selected = new ArrayList<>();
        if (cbChrome.isChecked()) selected.add("chrome");
        if (cbFirefox.isChecked()) selected.add("firefox");
        if (cbEdge.isChecked()) selected.add("edge");
        if (cbBrave.isChecked()) selected.add("brave");
        if (cbChromium.isChecked()) selected.add("chromium");

        if (selected.isEmpty()) {
            Toast.makeText(this, "No seleccionaste ningún navegador.", Toast.LENGTH_SHORT).show();
            showCertPanel();
            return;
        }

        for (String b : selected) {
            openPlayStore(packageFor(b));
        }
        status.setText("Se abrieron las páginas de instalación para: " + String.join(", ", selected) +
                "\n\nDespués de instalar, puedes configurar la firma digital abajo.");
        showCertPanel();
    }

    private void showCertPanel() {
        certPanel.setVisibility(View.VISIBLE);
        status.setText("Configura la firma digital/certificado: elige una opción.");
    }

    private String packageFor(String key) {
        switch (key) {
            case "chrome": return "com.android.chrome";
            case "firefox": return "org.mozilla.firefox";
            case "edge": return "com.microsoft.emmx";
            case "brave": return "com.brave.browser";
            case "chromium": return "org.chromium.chrome";
            default: return "com.android.chrome";
        }
    }

    private void openPlayStore(String pkg) {
        try {
            startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse("market://details?id=" + pkg)));
        } catch (Exception e) {
            startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse("https://play.google.com/store/apps/details?id=" + pkg)));
        }
    }

    private void installCertAll() {
        status.setText("Opción: instalar certificado en todos los navegadores detectados.\n" +
                "En Android, los certificados de usuario/CA se instalan en el almacén del sistema y los navegadores lo usan.\n" +
                "Selecciona tu archivo de certificado (.p12/.cer) en el siguiente diálogo.");
        pickCertFile();
    }

    private void installCertInstalled() {
        status.setText("Opción: instalar certificado en el navegador ya instalado.\n" +
                "En Android el certificado se instala a nivel de sistema; se abrirá el selector de certificado.");
        pickCertFile();
    }

    private void pickCertFile() {
        Intent intent = new Intent(Intent.ACTION_OPEN_DOCUMENT);
        intent.addCategory(Intent.CATEGORY_OPENABLE);
        intent.setType("*/*");
        String[] mimes = {"application/x-pkcs12", "application/x-x509-ca-cert", "application/x-x509-user-cert", "application/pkix-cert", "*/*"};
        intent.putExtra(Intent.EXTRA_MIME_TYPES, mimes);
        startActivityForResult(intent, REQ_PICK_CERT);
    }

    private void openSecuritySettings() {
        try {
            Intent intent = new Intent(Settings.ACTION_SECURITY_SETTINGS);
            startActivity(intent);
        } catch (Exception e) {
            Toast.makeText(this, "No se pudo abrir ajustes de seguridad.", Toast.LENGTH_SHORT).show();
        }
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode == REQ_PICK_CERT && resultCode == RESULT_OK && data != null) {
            Uri uri = data.getData();
            if (uri != null) {
                installCertificateFromUri(uri);
            }
        }
    }

    private void installCertificateFromUri(Uri uri) {
        try {
            // Let the system handle certificate installation
            Intent installIntent = KeyChain.createInstallIntent();
            // For user certs, we can also use the generic install intent
            // Fallback: open the file with system installer
            Intent intent = new Intent(Intent.ACTION_VIEW);
            intent.setDataAndType(uri, getContentResolver().getType(uri));
            intent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
            try {
                startActivity(intent);
                status.setText("Se abrió el instalador del sistema para el certificado:\n" + uri.toString() +
                        "\n\nSigue las instrucciones en pantalla para completar la instalación.");
            } catch (Exception e) {
                // Fallback to KeyChain install intent
                try {
                    startActivity(installIntent);
                    status.setText("Se abrió el instalador de certificados del sistema. Selecciona el certificado si se solicita.");
                } catch (Exception e2) {
                    // Last fallback: open security settings
                    openSecuritySettings();
                    status.setText("No se pudo abrir el instalador directo. Abre Ajustes > Seguridad > Cifrado y credenciales > Instalar certificado.");
                }
            }
        } catch (Exception e) {
            Toast.makeText(this, "Error: " + e.getMessage(), Toast.LENGTH_LONG).show();
        }
    }
}
