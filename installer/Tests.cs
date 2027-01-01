using System;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Text;
using System.Drawing;

namespace KA {
public class Tests {
    static void Check(bool condition,string title) {
        if(!condition) throw new Exception("Failed: "+title);
        Console.WriteLine("PASS "+title);
    }
    static void Reject(Action run,string title) {
        bool rejected=false;
        try {run();}catch(IOException){rejected=true;}catch(InvalidDataException){rejected=true;}
        Check(rejected,title);
    }
    static void LocalPaper(string url,string dest,int limit) {
        if(url.EndsWith("/KA-2027-Offline.zip"))File.Copy("output/KA-2027-Offline.zip",dest);
        else {
            string name=String.Join("/",url.Split('/').Reverse().Take(2).Reverse());
            File.Copy(name,dest);
        }
    }
    static byte[] Replace(byte[] bytes, string path, string value) {
        using(var mem=new MemoryStream()) {
            mem.Write(bytes,0,bytes.Length);mem.Position=0;
            using(var z=new ZipArchive(mem,ZipArchiveMode.Update,true)) {
                var old=z.GetEntry(path);if(old!=null)old.Delete();
                if(value!=null)using(var w=new StreamWriter(z.CreateEntry(path).Open()))w.Write(value);
            }
            return mem.ToArray();
        }
    }
    [STAThread]
    public static void Main(string[] args) {
        System.Net.ServicePointManager.SecurityProtocol=System.Net.SecurityProtocolType.Tls12;
        if(args.Contains("checksums")) {
            var names=new[]{"Cai-KA.exe","Cai-KA.command","KA-2027.zip","KA-2027-Codex.zip","ka-assistant.zip","ka-toan.zip","KA-2027-Offline.zip"};
            File.WriteAllLines("output/SHA256SUMS.txt",names.Select(n=>Package.Hash(File.ReadAllBytes(Path.Combine("output",n)))+"  "+n),Encoding.ASCII);
            return;
        }
        string temp=Path.Combine(Path.GetTempPath(),"KA-test-"+Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(temp);
        try {
            var home=Path.Combine(temp,"Hoc sinh 12");
            var local=Path.Combine(home,"Local");
            byte[] initial=Window.Resource("bank");
            var payload=new Package(initial).Files;
            byte[] mac=File.ReadAllBytes("output/Cai-KA.command");
            Check(mac.SequenceEqual(File.ReadAllBytes("installer/Cai-KA.command")) &&
                Encoding.UTF8.GetString(mac).StartsWith("#!/bin/bash\n") && !mac.Contains((byte)13),"Mac release is exact LF source");
            string tag=Encoding.UTF8.GetString(Window.Resource("version")).Trim();
            var desktop=payload["ChatGPT/KA-Desktop.txt"];
            var starter=Encoding.UTF8.GetString(payload["ChatGPT/Bat-dau-KA.txt"]).Trim();
            Check(desktop.SequenceEqual(payload[".agents/skills/ka-assistant/references/ka-desktop.md"]) &&
                new[]{"Kiem-tra.html","Hoc-va-tu-kiem.html"}.All(page=>Encoding.UTF8.GetString(payload[page]).Contains(starter)) &&
                File.Exists("output/ka-assistant.zip"),"same Desktop starter in both pages and tutor routing");
            using(var tutor=new ZipArchive(File.OpenRead("output/ka-assistant.zip"),ZipArchiveMode.Read)) {
                using(var stream=tutor.GetEntry("ka-assistant/ChatGPT/KA-Desktop.txt").Open())
                    Check(Package.Read(stream,1000000).SequenceEqual(desktop),"ChatGPT upload includes latest Desktop guide");
            }
            var policy=payload["ChatGPT/Cap-nhat.txt"];
            Check(policy.SequenceEqual(payload[".agents/skills/ka-assistant/references/cap-nhat.md"]),"same review guidance for both clients");
            // Older Windows versions accept seven top-level skill names. Keep math reachable from that package.
            var mathRoot=Package.Prefix+"ka-assistant/references/";
            Check(payload.ContainsKey(mathRoot+"toan-12.md") && payload.ContainsKey("ChatGPT/Toan-12.txt") &&
                payload[mathRoot+"kho-toan.md"].SequenceEqual(payload["ChatGPT/Kho-Toan.txt"]) &&
                payload[mathRoot+"chua-toan.md"].SequenceEqual(payload["ChatGPT/Chua/Chua-Toan.txt"]),"math in both tutor packages");
            using(var archive=new ZipArchive(File.OpenRead("output/ka-toan.zip"),ZipArchiveMode.Read)) {
                Check(archive.GetEntry("ka-toan/SKILL.md")!=null && archive.GetEntry("ka-toan/agents/openai.yaml")!=null,"standalone math skill");
                foreach(var part in new[]{"kho-kien-thuc","chua"}) {
                    var key=part=="chua"?"chua-toan.md":"kho-toan.md";
                    using(var stream=archive.GetEntry("ka-toan/references/"+part+".md").Open())
                        Check(Package.Read(stream,1000000).SequenceEqual(payload[mathRoot+key]),"standalone math sync "+part);
                    var body=Encoding.UTF8.GetString(payload[mathRoot+key]);
                    Check(Enumerable.Range(1,19).All(n=>Enumerable.Range(1,3).All(i=>
                        body.Split(new[]{"**T"+n.ToString("D2",System.Globalization.CultureInfo.InvariantCulture)+"."+i+"**"},StringSplitOptions.None).Length==2)),"57 math items "+part);
                }
            }
            var sources=Directory.GetFiles(".agents/skills","SKILL.md",SearchOption.AllDirectories)
                .Select(f=>Path.GetFileName(Path.GetDirectoryName(f))).OrderBy(n=>n).ToArray();
            Check(sources.Length==8 && sources.SequenceEqual(Package.Names.OrderBy(n=>n)),"install every repo skill");
            var compat=File.ReadAllBytes("output/KA-2027.zip");
            Check(new Package(compat,true).Legacy,"compatibility ZIP has seven skills");
            Reject(()=>new Package(compat),"reject seven-skill package for new installs");
            using(var offline=new ZipArchive(File.OpenRead("output/KA-2027-Offline.zip"),ZipArchiveMode.Read)) {
                foreach(string path in payload.Keys.Where(p=>p.StartsWith(Package.Prefix)))
                    using(var f=offline.GetEntry(path).Open())
                        Check(Package.Read(f,12000000).SequenceEqual(payload[path]),"offline matches "+path);
            }
            foreach(var path in payload.Keys.Where(p=>p.StartsWith(Package.Prefix+"ka-toan/")))
                Reject(()=>new Package(Replace(initial,path,null)),"reject missing "+path);
            var topics=new[]{"van","anh","su","dia"};
            var files=new[]{"Ngu-van","Tieng-Anh","Lich-su","Dia-li"};
            var counts=new[]{11,14,17,35};
            for(int j=0;j<topics.Length;j++) {
                var guide=payload[".agents/skills/ka-"+topics[j]+"/references/kho-kien-thuc.md"];
                Check(guide.SequenceEqual(payload["ChatGPT/Kho-"+files[j]+".txt"]) &&
                    Encoding.UTF8.GetString(guide).Split(new[]{"\n### "},StringSplitOptions.None).Length==counts[j]+1,"lesson count and sync "+topics[j]);
            }
            Check(Encoding.UTF8.GetString(payload["Theo-doi-trang.csv"]).Trim().Split('\n').Length==753,"all printed pages");
            const string series="Kết nối tri thức với cuộc sống";
            var tutors=payload.Keys.Where(p=>p.EndsWith("/SKILL.md")).ToArray();
            Check(tutors.Length==8 && tutors.Concat(new[]{"ChatGPT/Gia-su-2027.txt","ChatGPT/Cap-nhat.txt"}).All(p=>{
                var text=Encoding.UTF8.GetString(payload[p]);
                return text.Contains("Chỉ tìm và dùng học liệu trực tuyến thuộc bộ "+series+" lớp 12.") &&
                    text.Contains("Loại nguồn không xác minh được.") && text.Contains("Ghi tên sách, bài và liên kết gốc khi dùng.") &&
                    text.Contains("Chỉ dùng SGK lớp 12 thuộc bộ **"+series+"**") && (p==Package.Prefix+"ka-toan/SKILL.md" || text.Contains("Tiếng Anh 12 – Global Success"));
            }),"textbook series and online source rules across all KA tutors");
            foreach(var page in new[]{"Hoc-va-tu-kiem.html","Kiem-tra.html"}) {
                var html=Encoding.UTF8.GetString(payload[page]);
                Check(html.Contains(series) && html.Contains("Tiếng Anh 12 – Global Success"),"textbook series in "+page);
                Check(html.Contains("<strong>KA "+tag+"</strong>"),"release label in "+page);
                Check(html.Contains("id=\"checkKA\"") && html.Contains("id=\"ageKA\""),"review and update controls in "+page);
            }
            var app=new Installer(local,home);
            var cli=new Installer(Path.Combine(temp,"assist"),Path.Combine(temp,"ka-user"));
            app.FetchPaper=LocalPaper;
            if(!args.Contains("live"))cli.FetchPaper=LocalPaper;
            var cliDesktop=Path.Combine(temp,"desk");
            Window.InstallFromRequest(cli,typeof(Tests).Assembly.Location,cliDesktop);
            int expectedPapers=new PaperIndex(new Package(initial)).Entries.Count;
            Check(expectedPapers>0 && cli.PaperCount==expectedPapers && cli.Downloaded==expectedPapers,"cold install verifies every paper");
            cli.FetchPaper=(u,d,m)=>{throw new IOException("No download expected");};
            Window.InstallFromRequest(cli,typeof(Tests).Assembly.Location,cliDesktop);
            Check(cli.Downloaded==0,"no duplicate paper downloads");
            foreach(var name in sources)Check(File.Exists(Path.Combine(cli.Skills,name,"SKILL.md")),"assistant installed "+name);
            foreach(var path in payload.Keys.Where(p=>p.StartsWith(Package.Prefix+"ka-toan/"))) {
                File.Delete(Path.Combine(cli.Skills,path.Substring(Package.Prefix.Length)));
                File.Delete(Path.Combine(cli.App,"Codex",path.Substring(Package.Prefix.Length)));
            }
            Reject(cli.VerifyPapers,"verification fails without math skill");
            File.WriteAllBytes(Path.Combine(cli.Root,"installed.zip"),compat);
            File.WriteAllText(Path.Combine(cli.Root,"installed.txt"),tag+"\nuser\n"+Package.Hash(compat));
            var mathDir=Path.Combine(cli.Skills,"ka-toan");
            Reject(()=>Window.InstallFromRequest(cli,typeof(Tests).Assembly.Location,cliDesktop),"preserve existing math folder during migration");
            Directory.Delete(Path.Combine(mathDir,"agents"));
            Directory.Delete(Path.Combine(mathDir,"references"));
            Directory.Delete(mathDir);
            Window.InstallFromRequest(cli,typeof(Tests).Assembly.Location,cliDesktop);
            Check(cli.Downloaded==0 && File.Exists(Path.Combine(mathDir,"SKILL.md")),"upgrade same-tag seven skills to eight and reuse papers");
            string index=Encoding.ASCII.GetString(payload[PaperIndex.Name]);
            Reject(()=>new PaperIndex(new Package(Replace(initial,PaperIndex.Name,index.Replace("De-Van/","../")))),"unsafe paper path");
            string one=Path.Combine(cli.App,"De-Anh","A001.js");
            File.WriteAllText(one,"local edit");
            Reject(cli.VerifyPapers,"modified paper detected");
            Reject(()=>cli.Install(tag,null),"interrupted same-version sync");
            cli.FetchPaper=(u,d,m)=>File.WriteAllText(d,"wrong");
            Reject(()=>cli.Install(tag,null),"wrong paper hash");
            Check(File.ReadAllText(one)=="local edit","existing paper retained on error");
            cli.FetchPaper=LocalPaper;
            cli.Install(tag,null);
            cli.VerifyPapers();
            Check(cli.Downloaded==1 && File.ReadAllText(Directory.GetFiles(Path.Combine(cli.Root,"Paper-backups"),"A001.js",SearchOption.AllDirectories).Single())=="local edit","one repair with backup");
            File.Delete(one);
            cli.Install(tag,null);
            Check(cli.Downloaded==1 && File.Exists(one),"download only missing paper");
            string digest=Package.FileHash(one), newer=Package.Hash(Encoding.ASCII.GetBytes("new"));
            byte[] updated=Replace(initial,PaperIndex.Name,index.Replace(digest,newer));
            cli.FetchPaper=(u,d,m)=>File.WriteAllText(d,"wrong");
            Reject(()=>cli.Install("v999.0.0",updated),"reject incomplete upgrade");
            Check(new Installer(Path.Combine(temp,"assist"),Path.Combine(temp,"ka-user")).Tag==tag && Package.FileHash(one)==digest,"keep previous version on failure");
            cli.FetchPaper=(u,d,m)=>File.WriteAllBytes(d,Encoding.ASCII.GetBytes("new"));
            cli.Install("v999.0.0",updated);
            cli.VerifyPapers();
            Check(cli.Downloaded==1 && Package.FileHash(one)==newer,"one changed paper across releases");
            Check(File.Exists(cli.Launcher) && File.Exists(Path.Combine(cliDesktop,"KA On thi 2027.lnk")) && Directory.GetDirectories(cli.Skills).Length==sources.Length,"assistant install and repeat");
            Check(!app.Project && app.Tag==null,"new user");
            string student=Path.Combine(home,"KA-2027","Bai-kiem-tra","keep.json");
            Directory.CreateDirectory(Path.GetDirectoryName(student));File.WriteAllText(student,"private");
            string file=Package.Prefix+"ka-anh/SKILL.md";
            Reject(()=>new Package(Replace(initial,"../leak.txt","abc")),"path traversal");
            Reject(()=>new Package(Replace(initial,".agents/skills/ka-anh/references/aux.md","abc")),"reserved device");
            Reject(()=>new Package(Replace(initial,file,null)),"missing skill");
            Reject(()=>new Package(Replace(initial,"abc.exe","fake")),"unexpected file");
            Reject(()=>new Release{Digest="invalid"}.Verify(initial),"wrong SHA256");
            Reject(()=>Package.Parse("v1.0.0-beta"),"non-stable version");
            // Keep secondary rollback tests small. The assistant test above exercises every paper.
            var sample=String.Join("\n",index.Trim().Split('\n').Skip(1).GroupBy(x=>x.Substring(66).Split('/')[0]).Select(group=>group.First()));
            var small=Replace(initial,PaperIndex.Name,index.Substring(0,41)+sample+"\n");
            var old=Replace(Replace(small,"BAT-DAU.md","previous docs"),file,"---\nname: ka-anh\n---\nold");
            app.Install("v0.9.0",old);
            var skill=Path.Combine(app.Skills,"ka-anh","SKILL.md");
            Check(Directory.GetDirectories(app.Skills,"ka-*").Length==8&&File.Exists(Path.Combine(app.App,"Kiem-tra.html")),"install 8 skills and app");
            Window.Shortcut(Path.Combine(temp,"shortcut"),app);
            Check(File.Exists(Path.Combine(temp,"shortcut","KA On thi 2027.lnk")),"desktop shortcut");
            var docs=Path.Combine(app.App,"BAT-DAU.md");
            // Simulate the unmodified lightweight 3.2 layout (no paper index or folders).
            foreach(string rel in new PaperIndex(new Package(old)).Entries.Keys)File.Delete(Path.Combine(app.App,rel));
            File.Delete(Path.Combine(app.App,PaperIndex.Name));
            var legacy=Replace(old,PaperIndex.Name,null);
            File.WriteAllBytes(Path.Combine(app.Root,"installed.zip"),legacy);
            File.WriteAllText(Path.Combine(app.Root,"installed.txt"),"v0.9.0\nuser\n"+Package.Hash(legacy));
            Reject(app.VerifyPapers,"legacy installation requires migration");
            using(var locked=File.Open(docs,FileMode.Open,FileAccess.Read,FileShare.Read)) {
                Reject(()=>app.Install("v1.0.0",small),"locked target");
            }
            app=new Installer(local,home);
            app.FetchPaper=LocalPaper;
            Check(app.Tag=="v0.9.0"&&File.ReadAllText(skill).EndsWith("old")&&File.ReadAllText(docs)=="previous docs","rollback after partial write");
            if(args.Contains("live")) {
                var latest=Release.Latest();
                Console.WriteLine("GitHub latest: "+latest.Tag+" / local: "+tag);
                if(latest.Tag!=tag) {
                    Console.Error.WriteLine("GitHub is serving another release. Retry after the latest release is available.");
                    Environment.ExitCode=1;
                    return;
                }
                var real=latest.Fetch();
                Check(real.SequenceEqual(initial),"download and verify GitHub latest");
                app.Install(latest.Tag,real);
            } else app.Install("v1.0.0",small);
            Check(app.Tag!="v0.9.0" && !File.ReadAllText(skill).EndsWith("old") && File.ReadAllText(docs)!="previous docs","apply update");
            app.VerifyPapers();
            Check(app.Downloaded==app.PaperCount,"legacy installer acquired all five subjects");
            string installed=app.Tag;
            app.Install("v0.9.0",old);
            app.Install(installed,old);
            Check(!File.ReadAllText(skill).EndsWith("old"),"no downgrade or duplicate");
            File.WriteAllText(skill,"student edit");
            Reject(()=>app.Install("v999.1.2",old),"detect user modification");
            Check(File.ReadAllText(skill)=="student edit" && File.ReadAllText(student)=="private","preserve edits and history");
            var other=new Installer(Path.Combine(temp,"different"),home);
            other.FetchPaper=LocalPaper;
            Check(other.Project,"existing skills detected");
            other.Install(installed,small);
            Check(File.Exists(Path.Combine(other.App,file)) && File.ReadAllText(skill)=="student edit","project fallback");
            other.VerifyPapers();
            Check(sources.All(n=>File.Exists(Path.Combine(other.App,".agents","skills",n,"SKILL.md"))),"all eight skills installed in project");
            if(args.Contains("screen")) {
                using(var gui=new Window(new Installer(Path.Combine(temp,"screenshot"),Path.Combine(temp,"demo")))) {
                    gui.Opacity=0;gui.ShowInTaskbar=false;gui.Show();gui.Refresh();
                    using(var image=new Bitmap(gui.Width,gui.Height)){
                        gui.DrawToBitmap(image,new Rectangle(0,0,gui.Width,gui.Height));image.Save("output/preview.png");
                    }
                }
            }
            Check(!Directory.EnumerateFiles(temp,"*.bak",SearchOption.AllDirectories).Any(),"no orphaned backups");
        } finally {
            if(Path.GetDirectoryName(temp).TrimEnd('\\')==Path.GetTempPath().TrimEnd('\\')&&Path.GetFileName(temp).StartsWith("KA-test-"))
                Directory.Delete(temp,true);
        }
    }
}
}
