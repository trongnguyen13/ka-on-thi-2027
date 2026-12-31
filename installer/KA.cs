// Windows 10/11, .NET Framework 4.8. No elevated permissions or background service.
using System;
using System.IO;
using System.IO.Compression;
using System.Text;
using System.Text.RegularExpressions;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Net;
using System.Security.Cryptography;
using System.Web.Script.Serialization;
using System.Drawing;
using System.Diagnostics;
using System.Threading;
using System.Threading.Tasks;
using System.Windows.Forms;
[assembly: AssemblyTitle("KA Ôn thi 2027")]
[assembly: AssemblyProduct("KA Ôn thi 2027")]

namespace KA {
public class Package {
    public const string Prefix = ".agents/skills/";
    public static readonly string[] Names = {"ka-assistant","ka-van","ka-anh","ka-su","ka-dia","ka-cand","ka-planner"};
    static readonly string[] RootFiles = {"README.md","BAT-DAU.md","Kiem-tra.html","Hoc-va-tu-kiem.html","KA.py","Mo-KA.cmd","Doi-chieu-nguon.csv","Ngan-hang.md","Theo-doi-trang.csv"};
    public readonly Dictionary<string,byte[]> Files = new Dictionary<string,byte[]>(StringComparer.OrdinalIgnoreCase);
    static void Check(bool ok) { if(!ok) throw new InvalidDataException("Gói KA không hợp lệ hoặc thiếu tệp."); }
    public static Version Parse(string value) {
        Check(Regex.IsMatch(value,@"^v(0|[1-9][0-9]{0,4})\.(0|[1-9][0-9]{0,4})\.(0|[1-9][0-9]{0,4})\z"));
        return new Version(value.Substring(1));
    }
    public static string Hash(byte[] bytes) {
        using(var h=SHA256.Create()) return BitConverter.ToString(h.ComputeHash(bytes)).Replace("-","").ToLowerInvariant();
    }
    public static byte[] Read(Stream input, int max) {
        using(var output=new MemoryStream()) {
            var buf=new byte[32768]; int n;
            while((n=input.Read(buf,0,buf.Length))>0) {Check(output.Length+n<=max);output.Write(buf,0,n);}
            return output.ToArray();
        }
    }
    public Package(byte[] zip) {
        Check(zip.Length<=16000000);
        using(var archive=new ZipArchive(new MemoryStream(zip),ZipArchiveMode.Read)) {
            long total=0;
            Check(archive.Entries.Count<600);
            foreach(var e in archive.Entries) {
                string path=e.FullName;
                if(path.EndsWith("/") && e.Length==0) continue; // no directory entries extracted
                Check(path.Length<152 && Regex.IsMatch(path,@"^[a-zA-Z0-9._/-]+\z"));
                foreach(string chunk in path.Split('/')) {
                    Check(chunk.Length>0 && !chunk.EndsWith(".") &&
                      !Regex.IsMatch(chunk,@"^(CON|AUX|NUL|PRN|COM\d|LPT\d)(\.|$)",RegexOptions.IgnoreCase));
                }
                Check(RootFiles.Contains(path) || Regex.IsMatch(path,@"^ChatGPT/(Chua/)?[\w-]+\.txt\z") ||
                  (path.StartsWith(Prefix,StringComparison.Ordinal) && Names.Contains(path.Split('/')[2]) &&
                   Regex.IsMatch(path,@"^\.agents/skills/ka-[a-z]+/(SKILL\.md|agents/openai\.yaml|references/[\w-]+\.md|scripts/doc_(van|su|dia)\.py)\z")));
                Check(e.Length>0 && e.Length<=12000000 && (total+=e.Length)<=40000000 && !Files.ContainsKey(path));
                using(var input=e.Open()) {
                    byte[] bytes=Read(input,(int)e.Length);
                    Check(bytes.Length==e.Length);
                    Files.Add(path,bytes);
                }
            }
        }
        foreach(string name in Names) {
            var path=Prefix+name+"/SKILL.md";
            Check(Files.ContainsKey(path) && Regex.IsMatch(Encoding.UTF8.GetString(Files[path]),@"(?m)^name: "+name+@"\s*$"));
        }
        foreach(string file in RootFiles.Concat(new[]{"ChatGPT/Gia-su-2027.txt"})) Check(Files.ContainsKey(file));
        Check(Files["Kiem-tra.html"].Length>100000 && Files["Hoc-va-tu-kiem.html"].Length>10000);
    }
}
public class Release {
    public const string Web="https://github.com/trongnguyen13/ka-on-thi-2027";
    public const string Api="https://api.github.com/repos/trongnguyen13/ka-on-thi-2027/releases/latest";
    public string Tag, Digest;
    public static byte[] Download(string address,int max) {
        for(int i=0;i<5;i++) {
            var uri=new Uri(address);
            if(uri.Scheme!="https" || !uri.IsDefaultPort ||
               !new[]{"api.github.com","github.com","release-assets.githubusercontent.com","objects.githubusercontent.com"}.Contains(uri.Host))
                throw new InvalidDataException("Địa chỉ cập nhật không hợp lệ.");
            var req=(HttpWebRequest)WebRequest.Create(uri);
            req.UserAgent="KA-On-Thi-2027";req.Timeout=8500;req.ReadWriteTimeout=8500;
            req.AllowAutoRedirect=false;
            using(var response=(HttpWebResponse)req.GetResponse()) {
                int status=(int)response.StatusCode;
                if(status>=300&&status<400) {address=new Uri(uri,response.Headers["Location"]).AbsoluteUri; continue;}
                if(status!=200 || response.ContentLength>max)throw new InvalidDataException("Không tải được gói KA.");
                using(var stream=response.GetResponseStream()) return Package.Read(stream,max);
            }
        }
        throw new InvalidDataException("Không kết nối được máy chủ phát hành.");
    }
    public static Release Latest() {
        var json=Encoding.UTF8.GetString(Download(Api,1000000));
        var release=new JavaScriptSerializer().DeserializeObject(json) as Dictionary<string,object>;
        if((bool)release["draft"] || (bool)release["prerelease"])throw new InvalidDataException();
        var tag=(string)release["tag_name"]; Package.Parse(tag);
        foreach(Dictionary<string,object> asset in (object[])release["assets"]) {
            if((string)asset["name"]=="KA-2027.zip" && (string)asset["state"]=="uploaded")
                return new Release {Tag=tag,Digest=(string)asset["digest"]};
        }
        throw new InvalidDataException("Phiên bản chưa có gói KA-2027.zip.");
    }
    public byte[] Verify(byte[] bytes) {
        if(Digest!="sha256:"+Package.Hash(bytes))throw new InvalidDataException("Mã kiểm tra SHA-256 không khớp. Đã bỏ qua bản tải.");
        return bytes;
    }
    public byte[] Fetch() {
        Package.Parse(Tag);
        return Verify(Download(Web+"/releases/download/"+Tag+"/KA-2027.zip",16000000));
    }
}

public class Installer {
    public readonly string Root, Skills, Home;
    public string App {get{return Path.Combine(Root,"KA");}}
    public string Launcher {get{return Path.Combine(Root,"KA.exe");}}
    string Marker {get{return Path.Combine(Root,"installed.txt");}}
    public string Tag {get;private set;}
    public bool Project {get;private set;}
    public Installer(string local,string home) {
        Root=Path.GetFullPath(Path.Combine(local,"KA-On-Thi-2027"));
        Home=Path.GetFullPath(home);
        Skills=Path.Combine(Home,".agents","skills");
        Guard(Root);
        if(File.Exists(Marker)) {
            string[] v=File.ReadAllLines(Marker);
            if(v.Length!=3 || (v[1]!="project" && v[1]!="user")) throw new InvalidDataException("Không đọc được phiên bản đã cài.");
            Tag=v[0];Package.Parse(Tag);Project=v[1]=="project";
        } else {
            Project=Package.Names.Any(name=>Directory.Exists(Path.Combine(Skills,name)) ||
                Directory.Exists(Path.Combine(Home,".codex","skills",name)));
        }
    }
    static void Guard(string path) {
        for(string p=path; p!=null; p=Path.GetDirectoryName(p)) {
            if((File.Exists(p)||Directory.Exists(p))&&(File.GetAttributes(p)&FileAttributes.ReparsePoint)!=0)
                throw new IOException("Không thể cập nhật qua thư mục liên kết. "+p);
        }
    }
    static string Under(string parent,string rel) {
        string full=Path.GetFullPath(Path.Combine(parent,rel.Replace('/','\\')));
        if(!full.StartsWith(parent+Path.DirectorySeparatorChar,StringComparison.OrdinalIgnoreCase))
            throw new InvalidDataException();
        return full;
    }
    Dictionary<string,byte[]> Map(Package pack) {
        var map=new Dictionary<string,byte[]>(StringComparer.OrdinalIgnoreCase);
        foreach(var entry in pack.Files) {
            string name=entry.Key;byte[] contents=entry.Value;
            if(!Project) {
                if(name.StartsWith(Package.Prefix,StringComparison.Ordinal)) {
                    string relative=name.Substring(Package.Prefix.Length);
                    map.Add(Under(Skills,relative),contents);
                    name="Codex/"+relative;
                }
                if(name=="BAT-DAU.md"||name=="README.md")
                    contents=Encoding.UTF8.GetBytes(Encoding.UTF8.GetString(contents).Replace("](.agents/skills/","](Codex/"));
            }
            map.Add(Under(App,name),contents);
        }
        return map;
    }
    public void Install(string tag,byte[] zip) {
        Version next=Package.Parse(tag);
        if(Tag!=null && next<=Package.Parse(Tag))return;
        var files=Map(new Package(zip));
        string saved=Path.Combine(Root,"installed.zip");
        var prior=new Dictionary<string,byte[]>(StringComparer.OrdinalIgnoreCase);
        if(Tag!=null) {
            Guard(saved);
            var previous=File.ReadAllBytes(saved);
            if(Package.Hash(previous)!=File.ReadAllLines(Marker)[2]) throw new InvalidDataException("Không xác minh được bản cài trước.");
            prior=Map(new Package(previous));
        }
        var changes=new List<string>();
        foreach(var path in prior.Keys.Union(files.Keys,StringComparer.OrdinalIgnoreCase)) {
            Guard(path);
            byte[] oldBytes,newBytes;
            prior.TryGetValue(path,out oldBytes); files.TryGetValue(path,out newBytes);
            if(File.Exists(path)) {
                if(oldBytes==null || !File.ReadAllBytes(path).SequenceEqual(oldBytes))
                    throw new IOException("Tệp đã được chỉnh sửa. KA giữ nguyên tệp này và dừng cài đặt.\n"+path);
                if(newBytes!=null&&newBytes.SequenceEqual(oldBytes))continue;
            } else if(newBytes==null) continue;
            changes.Add(path);
        }
        if(Tag==null && (File.Exists(saved)||File.Exists(Launcher)))throw new IOException("Đã có tệp khác trong thư mục cài KA.");
        files[saved]=zip; changes.Add(saved);
        files[Marker]=Encoding.UTF8.GetBytes(tag+"\n"+(Project?"project":"user")+"\n"+Package.Hash(zip));changes.Add(Marker);
        var undo=new Stack<Action>();
        var leftovers=new List<string>();
        string suffix=".ka-"+Guid.NewGuid().ToString("N");
        bool completed=false;
        try {
            foreach(var target in changes) {
                string file=target, temp=file+suffix, backup=temp+".bak";
                Directory.CreateDirectory(Path.GetDirectoryName(file));
                bool existed=File.Exists(file);
                if(files.ContainsKey(file)) {
                    leftovers.Add(temp);
                    using(var stream=new FileStream(temp,FileMode.CreateNew,FileAccess.Write)) {
                        byte[] b=files[file];stream.Write(b,0,b.Length);stream.Flush(true);
                    }
                    if(existed)File.Replace(temp,file,backup);
                    else File.Move(temp,file);
                } else File.Move(file,backup);
                leftovers.Add(backup);
                undo.Push(delegate {
                    if(!existed)File.Delete(file);
                    else if(File.Exists(file))File.Replace(backup,file,null);
                    else File.Move(backup,file);
                });
            }
            Tag=tag;completed=true;
        } catch {
            bool restored=true;
            while(undo.Count>0)try{undo.Pop()();}catch{restored=false;}
            completed=restored;
            if(!restored)throw new IOException("Không thể phục hồi đủ tệp. Giữ các tệp .bak và đóng ứng dụng đang khóa tệp trước khi kiểm tra lại.");
            throw;
        } finally {
            if(completed)foreach(string path in leftovers)try{File.Delete(path);}catch(IOException){}catch(UnauthorizedAccessException){}
        }
    }
}

public class Window:Form {
    readonly Installer setup;
    readonly string version;
    readonly Label heading=new Label(),info=new Label(),status=new Label();
    readonly Button start=new Button(),study=new Button(),folder=new Button(),python=new Button(),check=new Button();
    readonly Color ink=Color.FromArgb(20,54,53), jade=Color.FromArgb(10,105,88);
    bool busy=false;
    public static byte[] Resource(string name) {
        using(var s=Assembly.GetExecutingAssembly().GetManifestResourceStream(name))return Package.Read(s,16000000);
    }
    public Window(Installer target) {
        setup=target;
        version=Encoding.UTF8.GetString(Resource("version")).Trim();
        Package.Parse(version);
        Text="KA · Ôn thi 2027";
        BackColor=Color.FromArgb(245,248,246);
        ForeColor=ink;
        Font=new Font("Segoe UI",10);
        FormBorderStyle=FormBorderStyle.FixedSingle;
        MaximizeBox=false;
        StartPosition=FormStartPosition.CenterScreen;
        AutoScaleDimensions=new SizeF(96,96);AutoScaleMode=AutoScaleMode.Dpi;
        ClientSize=new Size(586,460);
        var brand=new Label();
        Place(brand,"KA     /     LỚP 12                                          THPT    +    BỘ CÔNG AN",0,0,586,48);
        brand.BackColor=ink;brand.ForeColor=Color.White;brand.Padding=new Padding(25,0,0,0);
        brand.Font=new Font("Segoe UI",10,FontStyle.Bold);brand.TextAlign=ContentAlignment.MiddleLeft;
        Place(heading,"",26,66,545,49);heading.Font=new Font("Segoe UI",20,FontStyle.Bold);
        Place(info,"",29,122,530,98);
        Place(status,"",29,318,530,90);status.ForeColor=jade;
        Place(start,"Cài KA cho tài khoản này",29,224,259,52);
        Place(study,"Ôn theo bài",298,224,259,52);
        Place(folder,"Mở thư mục KA",29,280,250,34);
        Place(python,"Lưu qua Python",298,280,259,34);
        Place(check,"Kiểm tra cập nhật",28,409,245,36);
        var github=new Button();Place(github,"Hướng dẫn trên GitHub",298,409,259,36);
        foreach(var b in Controls.OfType<Button>()){
            b.FlatStyle=FlatStyle.Flat;b.FlatAppearance.BorderSize=0;b.Cursor=Cursors.Hand;
            b.BackColor=Color.White;b.ForeColor=ink;
        }
        start.BackColor=jade;start.ForeColor=Color.White;start.Font=new Font("Segoe UI",11,FontStyle.Bold);
        study.BackColor=Color.FromArgb(214,237,227);study.Font=start.Font;
        start.Click+=(s,e)=>{if(setup.Tag==null)FirstInstall();else Open("Kiem-tra.html");};
        study.Click+=(s,e)=>Open("Hoc-va-tu-kiem.html");
        folder.Click+=(s,e)=>Open("");
        python.Click+=(s,e)=>Open("Mo-KA.cmd");
        github.Click+=(s,e)=>Link(Release.Web+"#readme");
        check.Click+=(s,e)=>UpdateKA();
        FormClosing+=(s,e)=>{if(busy)e.Cancel=true;};
        Shown+=(s,e)=>{if(setup.Tag!=null){EnsureShortcut();UpdateKA();}};
        DrawState();
    }
    void Place(Control c,string text,int x,int y,int w,int h){
        c.Text=text;c.SetBounds(x,y,w,h);Controls.Add(c);
    }
    void DrawState() {
        bool done=setup.Tag!=null;
        heading.Text=done?"KA Ôn thi 2027   ·   "+setup.Tag:"Cài đặt KA Ôn thi 2027";
        info.Text=done?
            (setup.Project?"Đã có skill trùng tên. Mở thư mục KA làm dự án trong Codex.":"7 skill đã cài cho tài khoản này. Mở Codex và gõ $ka-assistant.")+
            "\nÔn và thi trên trình duyệt lưu riêng với chế độ Python.\nDùng cùng một cách mở để theo dõi tiến bộ.":
            "7 skill Codex  ·  Văn, Anh, Sử, Địa  ·  Ngân hàng tích hợp\n"+
            (setup.Project?"Đã có skill cùng tên. KA sẽ cài riêng trong dự án tại ":"Thư mục cài đặt cho tài khoản Windows hiện tại\n")+
            setup.Root;
        study.Visible=folder.Visible=python.Visible=check.Visible=done;
        start.Text=done?"Làm đề kiểm tra":"Cài đặt "+version;
        if(!done)status.Text="Khi mở KA, ứng dụng sẽ kiểm tra bản phát hành trên GitHub. Không gửi bài làm. Không cần quyền quản trị.";
        foreach(var b in new[]{start,study,folder,python,check})b.Enabled=!busy;
    }
    void Link(string path) {
        try{Process.Start(new ProcessStartInfo(path){UseShellExecute=true});}
        catch(Exception e){MessageBox.Show(e.Message,Text);}
    }
    void Open(string relative) {
        string path=Path.Combine(setup.App,relative);
        if(relative!=""&&!File.Exists(path)){MessageBox.Show("Không tìm thấy "+path,Text);return;}
        Link(path);
    }
    public static void Shortcut(string dir,Installer inst) {
        if(String.IsNullOrWhiteSpace(dir))return;
        Directory.CreateDirectory(dir);
        string path=Path.Combine(dir,"KA On thi 2027.lnk");
        if(File.Exists(path))return;
        dynamic shell=Activator.CreateInstance(Type.GetTypeFromProgID("WScript.Shell"));
        dynamic shortcut=shell.CreateShortcut(path);
        shortcut.TargetPath=inst.Launcher;shortcut.WorkingDirectory=inst.Root;
        shortcut.Description="KA Ôn thi 2027";shortcut.Save();
    }
    public static void InstallFromRequest(Installer target,string executable,string desktop) {
        var tag=Encoding.UTF8.GetString(Resource("version")).Trim();
        target.Install(tag,Resource("bank"));
        if(!File.Exists(target.Launcher))File.Copy(executable,target.Launcher,false);
        Shortcut(desktop,target);
        foreach(string name in Package.Names) {
            var skillPath=target.Project?Path.Combine(target.App,".agents","skills"):target.Skills;
            if(!File.Exists(Path.Combine(skillPath,name,"SKILL.md")))throw new IOException("Thiếu skill "+name);
        }
        if(!File.Exists(Path.Combine(target.App,"Kiem-tra.html")))throw new IOException("Thiếu phòng kiểm tra.");
    }
    void EnsureShortcut() {
        if(!File.Exists(setup.Launcher))File.Copy(Application.ExecutablePath,setup.Launcher,false);
        try {Shortcut(Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory),setup);}
        catch {MessageBox.Show("Không tạo được lối tắt. Hãy mở "+setup.Launcher,Text);}
    }
    void FirstInstall() {
        try{
            busy=true;DrawState();status.Text="Đang cài gói tích hợp…";Refresh();
            setup.Install(version,Resource("bank"));EnsureShortcut();
        }catch(Exception e){MessageBox.Show(e.Message,Text);}
        finally{busy=false;DrawState();}
        if(setup.Tag!=null) UpdateKA();
    }
    async void UpdateKA(){
        if(busy)return;
        busy=true;DrawState();
        status.Text="Đang kiểm tra phiên bản trên GitHub…";
        try{
            string result=await Task.Run(delegate {
                if(Package.Parse(version)>Package.Parse(setup.Tag))setup.Install(version,Resource("bank"));
                var latest=Release.Latest();
                if(Package.Parse(latest.Tag)<=Package.Parse(setup.Tag))
                    return "Đã có bản mới nhất. Mở biểu tượng KA On thi 2027 trên màn hình nền để tự kiểm tra cập nhật mỗi lần học.";
                byte[] zip=latest.Fetch();
                setup.Install(latest.Tag,zip);
                return "Đã cập nhật lên "+setup.Tag+". Mở lại Codex và trang học để dùng bản mới.";
            });
            status.Text=result;
        }catch(WebException){
            status.Text="Chưa kết nối được GitHub. Em vẫn có thể học bằng bản đang cài. KA sẽ thử lại lần sau.";
        }catch(Exception e){
            status.Text="Chưa cập nhật. "+e.Message;
            MessageBox.Show(status.Text,Text,MessageBoxButtons.OK,MessageBoxIcon.Warning);
        }finally{busy=false;DrawState();}
    }
    [STAThread]
    public static int Main(string[] args) {
        bool requested=args.Length==1 && args[0]=="--install";
        if(args.Length>0 && !requested)return 2;
        ServicePointManager.SecurityProtocol=SecurityProtocolType.Tls12;
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);
        using(var mutex=new Mutex(false,@"Local\KAOnThi2027-"+Environment.UserName.Replace('\\','-'))){
            try{
                bool ok;
                try{ok=mutex.WaitOne(0);}catch(AbandonedMutexException){ok=true;}
                if(!ok){if(!requested)MessageBox.Show("KA đang mở. Hãy quay lại cửa sổ KA hiện tại.","KA Ôn thi 2027");return 3;}
                var app=new Installer(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                                      Environment.GetFolderPath(Environment.SpecialFolder.UserProfile));
                if(requested)InstallFromRequest(app,Application.ExecutablePath,Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory));
                else Application.Run(new Window(app));
                return 0;
             }catch(Exception e){if(!requested)MessageBox.Show(e.Message,"KA Ôn thi 2027",MessageBoxButtons.OK,MessageBoxIcon.Warning);return 1;}
        }
    }
}
}
