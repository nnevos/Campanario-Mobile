package br.com.campanario.mobile;
import android.content.*;import android.database.*;import android.net.Uri;import android.os.ParcelFileDescriptor;import android.provider.OpenableColumns;import java.io.*;
public class UpdateProvider extends ContentProvider {
    public boolean onCreate(){return true;}
    private File file(Uri u){if(!"/update.apk".equals(u.getPath()))throw new SecurityException();return new File(getContext().getCacheDir(),"update.apk");}
    public String getType(Uri u){file(u);return "application/vnd.android.package-archive";}
    public ParcelFileDescriptor openFile(Uri u,String mode)throws FileNotFoundException{if(!mode.equals("r"))throw new SecurityException();return ParcelFileDescriptor.open(file(u),ParcelFileDescriptor.MODE_READ_ONLY);}
    public Cursor query(Uri u,String[] projection,String selection,String[] args,String sort){File f=file(u);String[] cols=projection==null?new String[]{OpenableColumns.DISPLAY_NAME,OpenableColumns.SIZE}:projection;MatrixCursor c=new MatrixCursor(cols);Object[] values=new Object[cols.length];for(int i=0;i<cols.length;i++){if(cols[i].equals(OpenableColumns.DISPLAY_NAME))values[i]="Campanario-Mobile.apk";if(cols[i].equals(OpenableColumns.SIZE))values[i]=f.length();}c.addRow(values);return c;}
    public Uri insert(Uri u,ContentValues v){throw new UnsupportedOperationException();}public int delete(Uri u,String s,String[] a){throw new UnsupportedOperationException();}public int update(Uri u,ContentValues v,String s,String[] a){throw new UnsupportedOperationException();}
}
