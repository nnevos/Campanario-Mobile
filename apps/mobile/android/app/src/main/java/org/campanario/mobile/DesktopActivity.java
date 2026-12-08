package org.campanario.mobile;

import android.Manifest;
import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.view.View;
import android.view.WindowInsets;
import android.widget.*;
import android.webkit.*;
import java.net.URI;
import java.util.Locale;

/** Displays the actual responsive desktop site, without a privileged JavaScript bridge. */
public final class DesktopActivity extends Activity {
    private WebView web;
    private String origin = "";
    private ValueCallback<Uri[]> files;
    private PermissionRequest pendingAudio;
    private GeolocationPermissions.Callback pendingGeo;
    private String pendingGeoOrigin;
    private static final int PICK=710, GEO=711, AUDIO=712;
    private String normalize(String raw) throws Exception {
        URI u=new URI(raw.trim());
        if(!"https".equalsIgnoreCase(u.getScheme())||u.getHost()==null||u.getUserInfo()!=null||u.getQuery()!=null||u.getFragment()!=null||!(u.getPath().isEmpty()||"/".equals(u.getPath())))throw new IllegalArgumentException();
        if(u.getPort()==0||u.getPort()>65535)throw new IllegalArgumentException();
        return "https://"+u.getHost().toLowerCase(Locale.ROOT)+(u.getPort()==-1||u.getPort()==443?"":":"+u.getPort());
    }
    private boolean trusted(String url){try{URI u=new URI(url);return !origin.isEmpty()&&origin.equals(normalize(new URI(u.getScheme(),u.getAuthority(),null,null,null).toString()));}catch(Exception e){return false;}}
    @Override public void onCreate(Bundle state){
        super.onCreate(state);
        LinearLayout root=new LinearLayout(this);root.setOrientation(LinearLayout.VERTICAL);root.setBackgroundColor(Color.rgb(9,10,12));
        root.setOnApplyWindowInsetsListener((v,i)->{v.setPadding(i.getSystemWindowInsetLeft(),i.getSystemWindowInsetTop(),i.getSystemWindowInsetRight(),i.getSystemWindowInsetBottom());return i;});
        LinearLayout bar=new LinearLayout(this);bar.setOrientation(LinearLayout.HORIZONTAL);
        Button config=new Button(this);config.setText("Servidor");config.setOnClickListener(v->configure());bar.addView(config,new LinearLayout.LayoutParams(0,-2,1));
        Button reload=new Button(this);reload.setText("Atualizar");reload.setOnClickListener(v->{if(!origin.isEmpty())web.loadUrl(origin+"/");});bar.addView(reload,new LinearLayout.LayoutParams(0,-2,1));
        Button field=new Button(this);field.setText("Field");field.setOnClickListener(v->startActivity(new Intent(this,MainActivity.class)));bar.addView(field,new LinearLayout.LayoutParams(0,-2,1));root.addView(bar);
        web=new WebView(this);web.setBackgroundColor(Color.rgb(9,10,12));root.addView(web,new LinearLayout.LayoutParams(-1,0,1));setContentView(root);root.requestApplyInsets();
        WebSettings s=web.getSettings();s.setJavaScriptEnabled(true);s.setDomStorageEnabled(true);s.setGeolocationEnabled(true);s.setAllowFileAccess(false);s.setAllowContentAccess(false);s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);s.setSafeBrowsingEnabled(true);s.setMediaPlaybackRequiresUserGesture(true);s.setJavaScriptCanOpenWindowsAutomatically(false);WebView.setWebContentsDebuggingEnabled(false);
        web.setWebViewClient(new WebViewClient(){
            @Override public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest r){if(trusted(r.getUrl().toString()))return false;if(r.isForMainFrame()&&"https".equals(r.getUrl().getScheme()))try{startActivity(new Intent(Intent.ACTION_VIEW,r.getUrl()));}catch(Exception ignored){}return true;}
            @Override public void onReceivedError(WebView v,WebResourceRequest r,WebResourceError e){if(r.isForMainFrame())Toast.makeText(DesktopActivity.this,"Servidor indisponivel. Confira PC, Tailscale e HTTPS.",Toast.LENGTH_LONG).show();}
        });
        web.setWebChromeClient(new WebChromeClient(){
            @Override public void onGeolocationPermissionsShowPrompt(String site,GeolocationPermissions.Callback cb){if(!trusted(site)){cb.invoke(site,false,false);return;}new AlertDialog.Builder(DesktopActivity.this).setMessage("Permitir que o Campanario consulte sua localizacao agora?").setNegativeButton("Nao",(d,w)->cb.invoke(site,false,false)).setOnCancelListener(d->cb.invoke(site,false,false)).setPositiveButton("Permitir",(d,w)->{if(checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION)==PackageManager.PERMISSION_GRANTED||checkSelfPermission(Manifest.permission.ACCESS_COARSE_LOCATION)==PackageManager.PERMISSION_GRANTED)cb.invoke(site,true,false);else{pendingGeo=cb;pendingGeoOrigin=site;requestPermissions(new String[]{Manifest.permission.ACCESS_FINE_LOCATION,Manifest.permission.ACCESS_COARSE_LOCATION},GEO);}}).show();}
            @Override public void onPermissionRequest(PermissionRequest r){runOnUiThread(()->{if(!trusted(r.getOrigin().toString())||r.getResources().length!=1||!PermissionRequest.RESOURCE_AUDIO_CAPTURE.equals(r.getResources()[0])){r.deny();return;}new AlertDialog.Builder(DesktopActivity.this).setMessage("Permitir microfone para esta conversa?").setNegativeButton("Nao",(d,w)->r.deny()).setOnCancelListener(d->r.deny()).setPositiveButton("Permitir",(d,w)->{if(checkSelfPermission(Manifest.permission.RECORD_AUDIO)==PackageManager.PERMISSION_GRANTED)r.grant(new String[]{PermissionRequest.RESOURCE_AUDIO_CAPTURE});else{pendingAudio=r;requestPermissions(new String[]{Manifest.permission.RECORD_AUDIO},AUDIO);}}).show();});}
            @Override public void onPermissionRequestCanceled(PermissionRequest r){if(pendingAudio==r)pendingAudio=null;}
            @Override public boolean onShowFileChooser(WebView v,ValueCallback<Uri[]> cb,FileChooserParams p){if(!trusted(v.getUrl())){cb.onReceiveValue(null);return true;}if(files!=null)files.onReceiveValue(null);files=cb;try{startActivityForResult(p.createIntent(),PICK);}catch(Exception e){files.onReceiveValue(null);files=null;}return true;}
        });
        try{origin=normalize(getPreferences(0).getString("origin",""));web.loadUrl(origin+"/");}catch(Exception e){configure();}
    }
    private void configure(){EditText input=new EditText(this);input.setSingleLine(true);input.setInputType(android.text.InputType.TYPE_CLASS_TEXT|android.text.InputType.TYPE_TEXT_VARIATION_URI);input.setHint("https://seu-pc.ts.net:8443");input.setText(origin);AlertDialog dialog=new AlertDialog.Builder(this).setTitle("Campanario Desktop").setMessage("Informe a URL HTTPS privada do servidor Desktop. A interface original sera carregada diretamente do PC.").setView(input).setNegativeButton("Cancelar",null).setPositiveButton("Conectar",null).create();dialog.setOnShowListener(d->dialog.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener(v->{try{String next=normalize(input.getText().toString());origin=next;getPreferences(0).edit().putString("origin",origin).apply();web.stopLoading();web.loadUrl(origin+"/");dialog.dismiss();}catch(Exception e){input.setError("Use apenas um endereco HTTPS, sem caminho.");}}));dialog.show();}
    @Override public void onRequestPermissionsResult(int code,String[] p,int[] g){super.onRequestPermissionsResult(code,p,g);if(code==GEO&&pendingGeo!=null){boolean ok=(checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION)==PackageManager.PERMISSION_GRANTED||checkSelfPermission(Manifest.permission.ACCESS_COARSE_LOCATION)==PackageManager.PERMISSION_GRANTED)&&trusted(pendingGeoOrigin);pendingGeo.invoke(pendingGeoOrigin,ok,false);pendingGeo=null;}if(code==AUDIO&&pendingAudio!=null){if(checkSelfPermission(Manifest.permission.RECORD_AUDIO)==PackageManager.PERMISSION_GRANTED&&trusted(pendingAudio.getOrigin().toString()))pendingAudio.grant(new String[]{PermissionRequest.RESOURCE_AUDIO_CAPTURE});else pendingAudio.deny();pendingAudio=null;}}
    @Override protected void onActivityResult(int r,int c,Intent data){super.onActivityResult(r,c,data);if(r==PICK&&files!=null){files.onReceiveValue(WebChromeClient.FileChooserParams.parseResult(c,data));files=null;}}
    @Override public void onBackPressed(){if(web!=null&&web.canGoBack())web.goBack();else super.onBackPressed();}
    @Override protected void onDestroy(){if(files!=null)files.onReceiveValue(null);if(pendingAudio!=null)pendingAudio.deny();if(pendingGeo!=null)pendingGeo.invoke(pendingGeoOrigin,false,false);if(web!=null)web.destroy();super.onDestroy();}
}
