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
    public static readonly string[] Names = {"ka-assistant","ka-van","ka-anh","ka-su","ka-dia","ka-cand","ka-planner","ka-toan"};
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
    public static string FileHash(string path) {
        using(var file=File.OpenRead(path))
        using(var h=SHA256.Create()) return BitConverter.ToString(h.ComputeHash(file)).Replace("-","").ToLowerInvariant();
    }
    public static byte[] Read(Stream input, int max) {
        using(var output=new MemoryStream()) {
            var buf=new byte[32768]; int n;
            while((n=input.Read(buf,0,buf.Length))>0) {Check(output.Length+n<=max);output.Write(buf,0,n);}
            return output.ToArray();
        }
    }
    public bool Legacy {get;private set;}
    public Package(byte[] zip,bool allowLegacy=false) {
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
        const string math=Prefix+"ka-toan/";
        Legacy=!Files.Keys.Any(p=>p.StartsWith(math,StringComparison.Ordinal));
        if(!Legacy) {
            foreach(string part in new[]{"agents/openai.yaml","references/chua.md","references/kho-kien-thuc.md"})
                Check(Files.ContainsKey(math+part));
        }
        foreach(string name in Names) {
            if(allowLegacy && Legacy && name=="ka-toan")continue;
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
        using(var output=new MemoryStream()) {
            DownloadTo(address,max,output);
            return output.ToArray();
        }
    }
    public static void DownloadTo(string address,int max,Stream output) {
        for(int i=0;i<5;i++) {
            var uri=new Uri(address);
            if(uri.Scheme!="https" || !uri.IsDefaultPort ||
               !new[]{"api.github.com","github.com","release-assets.githubusercontent.com","objects.githubusercontent.com","raw.githubusercontent.com"}.Contains(uri.Host))
                throw new InvalidDataException("Địa chỉ cập nhật không hợp lệ.");
            var req=(HttpWebRequest)WebRequest.Create(uri);
            req.UserAgent="KA-On-Thi-2027";req.Timeout=20000;req.ReadWriteTimeout=30000;
            req.AllowAutoRedirect=false;
            using(var response=(HttpWebResponse)req.GetResponse()) {
                int status=(int)response.StatusCode;
                if(status>=300&&status<400) {address=new Uri(uri,response.Headers["Location"]).AbsoluteUri; continue;}
                if(status!=200 || response.ContentLength>max)throw new InvalidDataException("Không tải được gói KA.");
                using(var stream=response.GetResponseStream()) {
                    var buffer=new byte[65536]; int count;
                    while((count=stream.Read(buffer,0,buffer.Length))>0) {
                        if((max-=count)<0)throw new InvalidDataException("Tệp tải quá lớn.");
                        output.Write(buffer,0,count);
                    }
                    return;
                }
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
            if((string)asset["name"]=="KA-2027-Codex.zip" && (string)asset["state"]=="uploaded")
                return new Release {Tag=tag,Digest=(string)asset["digest"]};
        }
        throw new InvalidDataException("Phiên bản chưa có gói KA-2027-Codex.zip.");
    }
    public byte[] Verify(byte[] bytes) {
        if(Digest!="sha256:"+Package.Hash(bytes))throw new InvalidDataException("Mã kiểm tra SHA-256 không khớp. Đã bỏ qua bản tải.");
        return bytes;
    }
    public byte[] Fetch() {
        Package.Parse(Tag);
        return Verify(Download(Web+"/releases/download/"+Tag+"/KA-2027-Codex.zip",16000000));
    }
}

public class PaperIndex {
    public const string Name="ChatGPT/De-goc.txt";
    public readonly string Revision;
    public readonly Dictionary<string,string> Entries=new Dictionary<string,string>();
    public PaperIndex(Package pack) {
        byte[] data;
        if(!pack.Files.TryGetValue(Name,out data))return; // installed before 3.3
        var lines=Encoding.ASCII.GetString(data).TrimEnd('\n').Split('\n');
        if(!Regex.IsMatch(lines[0],@"^[0-9a-f]{40}\z")||lines.Length>5001)
            throw new InvalidDataException("Mã phiên bản kho đề không hợp lệ.");
        Revision=lines[0];
        foreach(string line in lines.Skip(1)) {
            var m=Regex.Match(line,@"^([0-9a-f]{64})  (De-(?:Toan/M[0-9]{3}B?|(?:Van/V|Anh/A|Su/S|Dia/D)[0-9]{3})\.js)\z");
            if(!m.Success||Entries.ContainsKey(m.Groups[2].Value))throw new InvalidDataException("Danh mục đề không hợp lệ.");
            Entries.Add(m.Groups[2].Value,m.Groups[1].Value);
        }
        if(Entries.Keys.Select(x=>x.Split('/')[0]).Distinct().Count()!=5)
            throw new InvalidDataException("Thiếu môn trong danh mục đề.");
    }
    public static void Fetch(string address,string dest,int limit) {
        using(var stream=new FileStream(dest,FileMode.CreateNew,FileAccess.Write))
            Release.DownloadTo(address,limit,stream);
    }
    // Extract only explicitly indexed entries. Every file is verified before any swap.
    public void Stage(string tag,string stage,List<string> need,Action<string,string,int> fetch) {
        if(need.Count==0)return;
        using(var archive=need.Count==Entries.Count ? ColdStart(tag,stage,fetch) : null) {
            foreach(var name in need) {
                var dest=Path.Combine(stage,Path.GetFileName(name));
                if(archive==null) {
                    fetch("https://raw.githubusercontent.com/trongnguyen13/ka-on-thi-2027/"+Revision+"/"+name,dest,12000000);
                } else {
                    var entry=archive.GetEntry(name);
                    if(entry==null||entry.Length<1||entry.Length>12000000)throw new InvalidDataException("Thiếu hoặc sai tệp "+name);
                    using(var input=entry.Open())File.WriteAllBytes(dest,Package.Read(input,(int)entry.Length));
                }
                if(Package.FileHash(dest)!=Entries[name])throw new InvalidDataException("Sai SHA-256 của "+name);
            }
        }
    }
    static ZipArchive ColdStart(string tag,string stage,Action<string,string,int> fetch) {
        string path=Path.Combine(stage,"papers.zip");
        fetch(Release.Web+"/releases/download/"+tag+"/KA-2027-Offline.zip",path,400000000);
        return new ZipArchive(File.OpenRead(path),ZipArchiveMode.Read);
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
    public void UpgradeLauncher(string source) {
        Guard(Launcher);
        if(!File.Exists(Launcher)){File.Copy(source,Launcher,false);return;}
        if(Package.FileHash(Launcher)==Package.FileHash(source))return;
        string swap=Launcher+"."+Guid.NewGuid().ToString("N");
        File.Copy(source,swap,false);
        try{File.Replace(swap,Launcher,swap+".previous");}
        finally{if(File.Exists(swap))File.Delete(swap);}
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
    public Action<string,string,int> FetchPaper=PaperIndex.Fetch;
    public int PaperCount {get;private set;}
    public int Downloaded {get;private set;}
    Package Saved() {
        var path=Path.Combine(Root,"installed.zip");
        Guard(path);Guard(Marker);
        byte[] previous=File.ReadAllBytes(path);
        if(Package.Hash(previous)!=File.ReadAllLines(Marker)[2])throw new InvalidDataException("Không xác minh được bản cài trước.");
        return new Package(previous,true);
    }
    public bool NeedsSkills() {return Saved().Legacy;}
    public void VerifyPapers() {
        var saved=Saved();
        if(saved.Legacy)throw new InvalidDataException("Cần nâng cấp KA để cài đủ 8 skill.");
        var primary=(Project?Path.Combine(App,".agents","skills"):Skills)+Path.DirectorySeparatorChar;
        var mirror=Path.Combine(App,"Codex")+Path.DirectorySeparatorChar;
        foreach(var item in Map(saved)) {
            if(!item.Key.StartsWith(primary,StringComparison.OrdinalIgnoreCase) &&
               !item.Key.StartsWith(mirror,StringComparison.OrdinalIgnoreCase))continue;
            Guard(item.Key);
            if(!File.Exists(item.Key)||Package.FileHash(item.Key)!=Package.Hash(item.Value))
                throw new InvalidDataException("Thiếu hoặc sai nội dung skill "+item.Key);
        }
        var index=new PaperIndex(saved);
        if(index.Revision==null)throw new InvalidDataException("Cần nâng cấp bộ cài KA.");
        foreach(string key in new[]{"Kiem-tra.html",PaperIndex.Name}) {
            string path=Under(App,key);Guard(path);
            if(Package.FileHash(path)!=Package.Hash(saved.Files[key]))throw new InvalidDataException("Danh mục đã thay đổi.");
        }
        foreach(var entry in index.Entries) {
            var path=Under(App,entry.Key);Guard(path);
            if(Package.FileHash(path)!=entry.Value)throw new InvalidDataException("Sai SHA-256 của "+entry.Key);
        }
        PaperCount=index.Entries.Count;
    }
    public void Install(string tag,byte[] zip) {
        Version next=Package.Parse(tag);
        if(Tag!=null && next<Package.Parse(Tag))return;
        var old=Tag==null?null:Saved();
        // Old launchers can already have installed this tag from the compatibility ZIP.
        bool repair=tag==Tag && !old.Legacy;
        if(old!=null && old.Legacy && !Project &&
           (Directory.Exists(Path.Combine(Skills,"ka-toan")) || Directory.Exists(Path.Combine(Home,".codex","skills","ka-toan"))))
            throw new IOException("Đã có ka-toan cài riêng. Hãy sao lưu và chuyển thư mục đó ra ngoài trước khi nâng KA.");
        if(!repair && zip==null)throw new InvalidDataException("Cần bộ cài KA đủ 8 skill.");
        var pack=repair?old:new Package(zip);
        var index=new PaperIndex(pack);
        if(index.Revision==null)throw new InvalidDataException("Thiếu danh mục đề.");
        var previous=old==null?new Dictionary<string,string>():new PaperIndex(old).Entries;
        var files=Map(pack);
        string saved=Path.Combine(Root,"installed.zip");
        var prior=old==null?new Dictionary<string,byte[]>(StringComparer.OrdinalIgnoreCase):Map(old);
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
        var need=new List<string>();
        var staged=new Dictionary<string,string>();
        var id=Guid.NewGuid().ToString("N");
        var stage=Path.Combine(Root,".papers-"+id);
        foreach(var name in index.Entries.Keys.Union(previous.Keys)) {
            var path=Under(App,name);Guard(path);
            string before,after;
            previous.TryGetValue(name,out before);
            index.Entries.TryGetValue(name,out after);
            string actual=File.Exists(path)?Package.FileHash(path):null;
            if(actual==after)continue;
            if(actual!=null&&actual!=before) {
                if(before==null)throw new IOException("Trùng tệp riêng. KA giữ nguyên "+path);
                // Preserve local edits to managed papers, including a withdrawn paper.
                string backup=Under(Root,"Paper-backups/"+id+"/"+name);
                Guard(backup);
                if(new FileInfo(path).Length>12000000)throw new IOException("Hãy lưu riêng "+path);
                files.Add(backup,File.ReadAllBytes(path)); changes.Add(backup);
            }
            if(after!=null) {
                need.Add(name);
                staged.Add(path,Path.Combine(stage,Path.GetFileName(name)));
            }
            changes.Add(path);
        }
        if(!repair) {
            files[saved]=zip; changes.Add(saved);
            files[Marker]=Encoding.UTF8.GetBytes(tag+"\n"+(Project?"project":"user")+"\n"+Package.Hash(zip));changes.Add(Marker);
        }
        var undo=new Stack<Action>();
        var leftovers=new List<string>();
        string suffix=".ka-"+Guid.NewGuid().ToString("N");
        bool completed=false;
        try {
            if(need.Count>0) {
                Directory.CreateDirectory(stage);
                index.Stage(tag,stage,need,FetchPaper);
            }
            foreach(var target in changes) {
                string file=target, temp=file+suffix, backup=temp+".bak";
                Directory.CreateDirectory(Path.GetDirectoryName(file));
                bool existed=File.Exists(file);
                if(staged.ContainsKey(file)) {
                    if(existed)File.Replace(staged[file],file,backup);
                    else File.Move(staged[file],file);
                } else if(files.ContainsKey(file)) {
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
            PaperCount=index.Entries.Count;Downloaded=need.Count;
            Tag=tag;completed=true;
        } catch {
            bool restored=true;
            while(undo.Count>0)try{undo.Pop()();}catch{restored=false;}
            completed=restored;
            if(!restored)throw new IOException("Không thể phục hồi đủ tệp. Giữ các tệp .bak và đóng ứng dụng đang khóa tệp trước khi kiểm tra lại.");
            throw;
        } finally {
            try{if(Directory.Exists(stage))Directory.Delete(stage,true);}catch(IOException){}catch(UnauthorizedAccessException){}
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
        Shown+=(s,e)=>{if(setup.Tag!=null){UpdateKA();}};
        DrawState();
    }
    void Place(Control c,string text,int x,int y,int w,int h){
        c.Text=text;c.SetBounds(x,y,w,h);Controls.Add(c);
    }
    void DrawState() {
        bool done=setup.Tag!=null;
        heading.Text=done?"KA Ôn thi 2027   ·   "+setup.Tag:"Cài đặt KA Ôn thi 2027";
        info.Text=done?
            (setup.Project?"Đã có skill trùng tên. Mở thư mục KA làm dự án trong Codex.":"Mở lại Codex và gõ $ka-assistant hoặc $ka-toan.")+
            "\nÔn và thi trên trình duyệt lưu riêng với chế độ Python.\nDùng cùng một cách mở để theo dõi tiến bộ.":
            "8 skill Codex  ·  Văn, Toán, Anh, Sử, Địa  ·  Thi thử THPT\n"+
            (setup.Project?"Đã có skill cùng tên. KA sẽ cài riêng trong dự án tại ":"Thư mục cài đặt cho tài khoản Windows hiện tại\n")+
            setup.Root;
        study.Visible=folder.Visible=python.Visible=check.Visible=done;
        start.Text=done?"Làm đề kiểm tra":"Cài đặt "+version;
        if(!done)status.Text="Lần đầu tải đủ năm môn từ GitHub (khoảng 138 MB). Lần sau chỉ tải đề thiếu hoặc thay đổi. KA không gửi bài làm.";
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
        if(target.Tag==tag)target.UpgradeLauncher(executable);
        target.VerifyPapers();
        Shortcut(desktop,target);
        foreach(string name in Package.Names) {
            var skillPath=target.Project?Path.Combine(target.App,".agents","skills"):target.Skills;
            if(!File.Exists(Path.Combine(skillPath,name,"SKILL.md")))throw new IOException("Thiếu skill "+name);
        }
        if(!File.Exists(Path.Combine(target.App,"Kiem-tra.html")))throw new IOException("Thiếu phòng kiểm tra.");
    }
    void EnsureShortcut() {
        if(Package.Parse(version)>=Package.Parse(setup.Tag))setup.UpgradeLauncher(Application.ExecutablePath);
        try {Shortcut(Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory),setup);}
        catch {MessageBox.Show("Không tạo được lối tắt. Hãy mở "+setup.Launcher,Text);}
    }
    async void FirstInstall() {
        try{
            busy=true;DrawState();status.Text="Đang cài KA và tải kho đề năm môn (khoảng 138 MB)…";
            await Task.Run(()=>{setup.Install(version,Resource("bank"));setup.VerifyPapers();});EnsureShortcut();
            status.Text="Đã xác minh 8 skill và "+setup.PaperCount+" tệp đề. Có thể học ngoại tuyến.";
        }catch(Exception e){MessageBox.Show(e.Message,Text);}
        finally{busy=false;DrawState();}
    }
    public static void RefreshInstalled(Installer target) {
        if(target.Tag==null)throw new InvalidDataException("Chưa cài KA.");
        var latest=Release.Latest();
        if(Package.Parse(latest.Tag)>Package.Parse(target.Tag) || (latest.Tag==target.Tag && target.NeedsSkills()))target.Install(latest.Tag,latest.Fetch());
        else target.Install(target.Tag,null);
    }
    async void UpdateKA(){
        if(busy)return;
        busy=true;DrawState();
        status.Text="Đang kiểm tra phiên bản và đồng bộ đề năm môn. Lần đầu tải khoảng 138 MB…";
        try{
            string result=await Task.Run(delegate {
                if(Package.Parse(version)>Package.Parse(setup.Tag))setup.Install(version,Resource("bank"));
                RefreshInstalled(setup);
                setup.VerifyPapers();
                return "KA "+setup.Tag+" · Đã xác minh 8 skill và "+setup.PaperCount+" tệp đề của 5 môn, tải "+setup.Downloaded+" tệp. Có thể học ngoại tuyến.";
            });
            EnsureShortcut();status.Text=result;
        }catch(WebException){
            status.Text="Chưa kết nối được GitHub. Em vẫn có thể học bằng bản đang cài. KA sẽ thử lại lần sau.";
        }catch(Exception e){
            status.Text="Chưa cập nhật. "+e.Message;
            MessageBox.Show(status.Text,Text,MessageBoxButtons.OK,MessageBoxIcon.Warning);
        }finally{busy=false;DrawState();}
    }
    [STAThread]
    public static int Main(string[] args) {
        bool requested=args.Length==1;
        if(args.Length>0 && (!requested||!new[]{"--install","--update","--verify","--verify-papers","--verify-skills"}.Contains(args[0])))return 2;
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
                if(requested && (args[0]=="--verify"||args[0]=="--verify-papers"||args[0]=="--verify-skills"))app.VerifyPapers();
                else if(requested && args[0]=="--update"){RefreshInstalled(app);app.VerifyPapers();}
                else if(requested)InstallFromRequest(app,Application.ExecutablePath,Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory));
                else Application.Run(new Window(app));
                return 0;
             }catch(Exception e){if(!requested)MessageBox.Show(e.Message,"KA Ôn thi 2027",MessageBoxButtons.OK,MessageBoxIcon.Warning);return 1;}
        }
    }
}
}
