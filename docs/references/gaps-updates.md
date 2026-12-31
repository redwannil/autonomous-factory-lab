# 文獻缺漏盤點 C：車隊更新、放行測試、模擬可信度 · Literature gaps C: fleet updates, release testing, trust in simulation

> **更正（2026-12-25）：** 之後讀了許多論文的全文或部分全文，下文有些句子因此不正確。以各檔的「更正」表為準：[規劃](fulltext-planning.md)、[故障](fulltext-failures.md)、[可靠度](fulltext-reliability.md)、[更新](fulltext-updates.md)。**Correction:** many papers have since been read in full or in part, and some sentences below turned out wrong. The tables of corrections in those four files take precedence.

**讀到什麼程度 · How much was read**：做了 39 次搜尋（2026-12-25）。試開 5 份原文（UN R156、Mirage、GAO、Gandalf、arXiv 2609.34878），全部被網路限制擋下。所以每一列都**只看過搜尋摘要**，標「摘要片段」的是摘要引用了原文的句子。引用數字前請先讀原文。

39 searches were made. Five originals were tried (UN R156, Mirage, GAO, Gandalf, arXiv 2609.34878) and all were blocked by the network. Every row was therefore **seen only as a search summary**; "quoted lines" means the summary quoted the source. Read the original before citing a number.

## 缺漏總評 · What was missing

1. **法規和標準完全沒有。** 車輛更新的國際規定、歐盟機械法規都沒提到。Rules and standards were absent: neither vehicle update rules nor the EU machinery law.
2. **分批更新的學術源頭沒有引用**：Mirage (2007)、升級為何失敗 (2009)、Azure 的 Gandalf (2020)。The research roots of staged updates were not cited.
3. **統計基礎只引用應用，沒引用源頭**：多次檢查會提高誤停、隨時有效的檢定、可靠度驗證標準。The statistics cited uses, not origins: repeated looks, always-valid tests, reliability test standards.
4. **製造業的「維修空檔」研究沒提到**，它和「趁充電時更新」是同一個想法。Manufacturing work on maintenance windows was missing; it is the same idea as updating at the charger.
5. **沒有說明模型如何驗證**：Sargent、VDI 3633、ASME V&V 40。How the model is validated had no reference at all.

## 1. 分批更新與升級失敗 · Staged updates and why upgrades fail

| 來源 Source | 內容 What it shows | 和我們的關係 Relation to ours | 類型 Kind | 讀到 Read |
|---|---|---|---|---|
| [Crameri, Knezevic, Kostic, Bianchini & Zwaenepoel, Staged Deployment in Mirage, SOSP 2007](https://infoscience.epfl.ch/record/108844/files/mirage-sosp07.pdf?version=1) | 依環境和設定把機器分群，再一群一群更新、測試、回報問題。Groups machines by environment and setup, then updates group by group with testing and problem reports. | **已有做法 Already does it**：分批更新的源頭。U5 隨機選批，沒有保證每種機型都先試到。An origin of staged updates. U5 picks at random and does not ensure every type is tried early. | 經典 classic | 搜尋摘要，摘要片段 search summary, quoted lines |
| [US 8135775, Staged deployment of software](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8135775) | 題目是分批部署軟體；內容與權利人未讀。Titled staged deployment of software; content and owner not read. | 可能是先前技術 Possible prior art | 專利 patent | 只有標題 title only |
| [Dumitraș & Narasimhan, Why Do Upgrades Fail?, Middleware 2009](https://www.pdl.cmu.edu/ftp/ProblemDiagnosis/dumitras09whydoupgradesfail.pdf) | 升級失敗的首要原因是升級過程出錯，例如相依關係斷掉，不只是新版有錯。逐台更新時新舊並存，會碰到這種問題。The leading cause is the upgrade procedure, such as broken dependencies, not only bugs in the new version. Rolling upgrades mix versions and are exposed to this. | **反駁一個假設 Contradicts an assumption**：我們只模擬「新版失敗率較高」和 1% 安裝失敗，沒有新舊不相容。We model only a higher failure rate and 1% failed installs, never old and new versions clashing. | 經典 classic | 搜尋摘要 search summary |
| [Li et al., Gandalf, NSDI 2020](https://www.usenix.org/conference/nsdi20/presentation/li) | Azure 用它決定繼續或停止上線，已運作超過 18 個月。資料面：精確率 92.4%、找回率 100%；控制面：94.9% 與 99.8%。最常抓到不相容問題；多數嚴重問題在 1 小時內出現，較晚的由另一層分析處理。Azure's go or stop service, over 18 months in use. Data plane: precision 92.4%, recall 100%; control plane: 94.9% and 99.8%. It mostly caught incompatibility; most severe issues show within 1 hour, later ones go to a second layer. | 支持「上線後繼續看」；它同時看快、慢兩種時間。我們的 12 小時延遲錯誤是較少見的情況。Supports watching afterwards, using a fast and a slow view. Our 12-hour bug is the rarer case. | 業界研究 industry study | 搜尋摘要，摘要片段 search summary, quoted lines |
| [Reference vehicle selection for test-fleet updates, Algorithms (MDPI), 2026](https://www.mdpi.com/1999-4893/19/11/988) | 先挑一小組能涵蓋各種設定的車，人工確認後其他車才更新。Picks a small set of vehicles that covers the setups, checks it by hand, then updates the rest. | 方法 Method：依涵蓋範圍選首批，可和 U5 比。Choosing the first batch by coverage; can be compared with U5. | 近年 recent | 搜尋摘要 search summary |
| [Synthesizing Update Schedules, arXiv 2609.34878, 2026](https://arxiv.org/pdf/2609.34878) | 把「系統要運轉」和「要更新」當成對局，算出不必全面停機的更新計畫。Treats running and updating as a game and computes a plan that avoids a full shutdown. | **最近的理論對手 Closest theory work**：它求計畫，我們用模擬比較現成策略。It computes a plan; we compare given strategies by simulation. | 近年 recent | 搜尋摘要 search summary |

## 2. 法規與標準 · Rules and standards

| 來源 Source | 內容 What it shows | 和我們的關係 Relation to ours | 類型 Kind | 讀到 Read |
|---|---|---|---|---|
| [UN Regulation No. 156 (EU 2021/388)](https://eur-lex.europa.eu/eli/reg/2021/388/oj) | 車廠要有軟體更新管理制度。依次級來源，更新失敗時車輛要能回到前一版或進入安全狀態。Vehicle makers need an update management system. Per secondary sources, a failed update must end in the previous version or a safe state. | 支持 R2 雙系統。它不規定產量或批次。Supports the dual system (R2). It sets nothing on output or batches. | 法規 rule | 搜尋摘要，條文未讀 clauses not read |
| UN Regulation No. 155、ISO/SAE 21434 | 車輛資安管理。這次沒有查到摘要。Vehicle cybersecurity management. No summary was seen this time. | 背景 Background | 法規、標準 | **未查證 not verified** |
| [ISO 24089:2023](https://www.iso.org/standard/77796.html)（增修 amendment 1:2024） | 道路車輛軟體更新工程：組織、專案、更新包的組合與部署。不指定技術。Software update engineering for road vehicles, from organisation to deployment. Prescribes no technology. | 工廠機器人沒有找到對應的標準；可借用名詞。No equivalent for factory robots was found; its terms can be borrowed. | 標準 standard | 搜尋摘要 search summary |
| [GB 44496-2024 汽车软件升级通用技术要求](https://www.ithome.com/0/793/286.htm) | 中國強制標準，2026-01-01 起對新車型實施。涵蓋用戶告知、電量保障、失敗處理。China's mandatory vehicle update standard, for new types from 2026-01-01. Covers telling the user, enough battery charge and failure handling. | 支持「電量」是更新的條件；我們沒有模擬最低電量。Supports battery charge as a condition; we model no minimum. | 標準 standard | 搜尋摘要（中文新聞）search summary of news |
| [EU Machinery Regulation 2023/1230（歐盟機械法規）](https://osha.europa.eu/en/legislation/directive/regulation-20231230eu-machinery) · [德文說明 German guide, IHK](https://www.ihk.de/rhein-neckar/innovation/innovationsberatung/ce-kennzeichnung/ce-kennzeichnung-leitfaden-eu-maschinenverordnung-5983440) | 2027-01-20 起適用。原廠未規劃的數位改動若帶來新風險，可能算「重大變更」，改的人要承擔製造商責任。原廠已規劃的更新不算。Applies from 2027-01-20. A digital change the maker did not plan and that adds risk can be a "substantial modification", and whoever makes it takes on the maker's duties. Updates the maker planned do not count. | **我們沒有涵蓋 Not covered**：誰可以更新、是否要重新評估，可能比技術更限制時程。Who may update, and whether a new assessment is needed, may limit timing more than technology. | 法規 rule | 搜尋摘要（次級來源）secondary sources |
| [EU Cyber Resilience Act 2024/2847, reporting](https://digital-strategy.ec.europa.eu/en/policies/cra-reporting) | 2026-09-11 起要通報遭利用的漏洞；主要義務自 2027-12-11 起。Reporting of exploited flaws since 2026-09-11; main duties from 2027-12-11. | 安全更新有時限，「等下次充電」可能太慢。附件一的更新條文未查證。Security fixes have deadlines, so waiting for a charge may be too slow. The update clauses in Annex I were not verified. | 法規 rule | 搜尋摘要 search summary |
| [ISO 10218:2025（工業機器人安全）](https://www.mmh.com/article/iso-updates-industrial-robot-safety-standards-2025/) | 2011 年後第一次大改版，納入資安。廠商訪談提到安全的更新，以及設備改動後要重新評估風險。First major revision since 2011, now with cybersecurity. A maker's interview mentions secure updates and a new risk assessment after changes. | 移動機器人的 ISO 3691-4 對更新的規定**沒有查到**。What ISO 3691-4 (mobile robots) says on updates was **not found**. | 標準 standard | 搜尋摘要（新聞）search summary of news |
| [ISA/IEC TR 62443-2-3](https://www.isa.org/standard/isa-tr62443-2-3) | 工控系統的更新管理：裝哪些、是否先測、何時裝、是否裝成功。Patch management for industrial control: which, tested or not, when, and whether it worked. | 方法 Method：工廠端「何時更新」的標準用語。Standard terms for the factory side of "when". | 標準 standard | 搜尋摘要 search summary |
| [IETF RFC 9019, 2021](https://www.rfc-editor.org/rfc/rfc9019.html) · [Uptane](https://www.usenix.org/publications/login/summer2017/kuppusamy) | 小型裝置與車輛的安全更新架構；確保更新檔可信。Secure update designs for small devices and vehicles; they make sure the update can be trusted. | 我們假設更新檔一定可信、送得到。We assume the update is genuine and always arrives. | 標準、研究 | 搜尋摘要 search summary |

## 3. 真實事故 · Real incidents

| 來源 Source | 內容 What it shows | 和我們的關係 Relation to ours | 類型 Kind | 讀到 Read |
|---|---|---|---|---|
| [GAO-24-107733](https://gao.gov/products/gao-24-107733) · [CrowdStrike 國會證詞 testimony, 2024-09-24](https://homeland.house.gov/wp-content/uploads/2024/09/2024-09-24-HRG-CIP-Testimony-Meyers.pdf) | 微軟估計約 850 萬台 Windows 裝置受影響，不到全部的 1%。事後改為分階段推出。Microsoft estimated about 8.5 million Windows devices, under 1% of all. Releases became phased afterwards. | 支持 Supports：不分批的代價（U1）。The cost of not staging (U1). | 事故 incident | 搜尋摘要 search summary |
| [Rivian 2023.42 更新 update, 2023-11](https://electrek.co/2023/11/15/rivian-fixes-infotainment-software-bug-via-ota-around-3-affected/) | 送錯版本、憑證錯誤，約 3% 的車中控畫面失效；測試車沒出現問題。約 36 小時後備好修正。A wrong build with wrong certificates disabled the main screen in about 3% of vehicles; the test vehicles did not show it. A fix was ready in about 36 hours. | 支持 W8「測不到」與分批。錯在送出過程，不在軟體本身。Supports W8's missed faults and staging. The fault was in the release step, not the software. | 事故 incident | 搜尋摘要 search summary |
| [Waymo 召回 recall, 2026-05](https://techcrunch.com/2026/05/12/waymo-issues-recall-to-deal-with-a-flooding-problem/) | 3,791 輛自駕計程車會開進淹水道路，用遠端更新處理。3,791 robotaxis could drive into flooded roads; handled by remote update. | 全車隊共用同一個錯誤。機器人車隊也會如此。One fault shared by the whole fleet, as in a robot fleet. | 事故 incident | 搜尋摘要 search summary |
| [Zoox 召回 recall, 2024](https://electrek.co/2026/05/waymo-recalls-3791-robotaxis/) · [Cruise, 2022](https://techcrunch.com/2022/09/01/gms-cruise-recalls-updates-software-in-80-robotaxis-following-crash) | Zoox 258 輛（異常急煞）；Cruise 80 輛（車禍後）。都用軟體更新處理。258 Zoox vehicles (hard braking) and 80 Cruise (after a crash), both by software. Zoox 的數字來自搜尋摘要，連結頁是否載明未確認 the Zoox link was not confirmed to carry the figure. | 背景 Background | 事故 incident | 搜尋摘要 search summary |
| [Toyota, 2023-08-29](https://www.networkworld.com/article/3706291/disk-space-shortage-shuttered-toyota-assembly-plants.html) | 訂料伺服器在例行維護時磁碟不足而停擺，備援同時失效；日本 14 座工廠、28 條線停產。Routine maintenance ran the parts-order servers out of disk space and the backup failed the same way; 14 plants and 28 lines stopped. | **我們漏掉的風險 Risk we miss**：更新中央系統，比更新機器人更可能停掉全廠。不是軟體更新，但是維護造成的。Work on the central system can stop everything, unlike robots one by one. It was maintenance, not an update. | 事故 incident | 搜尋摘要 search summary |

**沒有找到 · Not found**：在 1 次深入搜尋中，沒有找到「更新出錯使工廠或倉庫機器人停擺」且有名字、有數字的案例。這不代表沒發生過。One deep search found no named case with figures of a bad update stopping factory or warehouse robots. That does not mean none happened.

## 4. 機器人更新的實務 · How robots are updated in practice

| 來源 Source | 內容 What it shows | 和我們的關係 Relation to ours | 類型 Kind | 讀到 Read |
|---|---|---|---|---|
| [MiR 版本說明 release notes, 2023 (2.x)](https://hartfiel.zendesk.com/hc/en-us/articles/21702733800347--MiR-Software-Release-Note-12-05-2023) | 同一個 MiR Fleet 下的機器人，都要和管理系統使用**同一版**軟體；更新時機器人會停止。All robots under one MiR Fleet must run the **same version** as the fleet software; a robot stops while updating. | **和我們的假設衝突 Conflicts with our assumption**：U2、U4–U8 都要新舊版混用數小時。新版 3.x 是否仍如此未確認。U2 and U4–U8 all need mixed versions for hours. Whether 3.x keeps this rule is not confirmed. | 業界 industry | 搜尋摘要，摘要片段 quoted lines |
| [OTTO, Installing vehicle software](https://help.ottomotors.com/sw220/commissioning/system-deployment/installing-vehicle-software) | 機器人的軟體要和 Fleet Manager 的版本相符。Robot software must match the version of the Fleet Manager. | 和 MiR 相同；促成 [W29](../findings/W29-one-version.md)。As with MiR; the reason for W29. | 業界 industry | 搜尋摘要 search summary, 2026-12-31 |
| [MiR Fleet](https://mobile-industrial-robots.com/products/software/mir-fleet) | 一套管理系統最多 100 台。One system manages up to 100 robots. | 1,000 台可能是約 10 個以上的車隊。1,000 robots may mean ten or more fleets. | 業界 industry | 搜尋摘要 search summary |
| [aws-samples/ros2-ota-firmware-updates](https://github.com/aws-samples/ros2-ota-firmware-updates) | ROS 2 車隊的更新範例，可追蹤並退回。Sample updates for ROS 2 fleets with tracking and rollback. | 已有做法 Already does it：U2 的零件 parts of U2 | 業界 industry | 搜尋摘要 search summary |
| [Open Robotics 論壇 forum: Is OTA for ROS 2 robots a solved problem?](https://discourse.openrobotics.org/t/is-ota-for-ros-2-robots-a-solved-problem/58933) · [防止更新後變磚 avoiding bricked robots](https://discourse.openrobotics.org/t/how-are-you-handling-firmware-updates-on-fleet-robots-without-bricking-one/57050) | 使用者說找不到專為 ROS 2 設計的更新工具；建議先讓機器人停下工作、更新、確認再回來。A user found nothing built for ROS 2; advice is to take the robot out of work, update, check, return. | 支持 Supports：需求真實存在。意見，不是研究。The need is real. Opinion, not research. | 業界 industry | 搜尋摘要 search summary |
| [阿里云 批量升級 Alibaba Cloud batch update](https://help.aliyun.com/en/iot/user-guide/initiate-a-batch-update) | 先驗證韌體，再分批推送並查看結果。Check firmware first, then send in batches and view results. | 已有做法 Already does it | 業界（中文）industry | 搜尋摘要 search summary |

中文和日文搜尋（各 1 次）都沒有找到機器人車隊「分批、可退版、不停產」的公開做法或研究。One search each in Chinese and Japanese found no published practice or study of staged, reversible robot fleet updates without stopping production.

## 5. 生產中更新與維修空檔 · Updating during production and maintenance windows

| 來源 Source | 內容 What it shows | 和我們的關係 Relation to ours | 類型 Kind | 讀到 Read |
|---|---|---|---|---|
| [Gu, Jin, Guo & Ni, Active maintenance opportunity windows, 2017](https://eld.bl.uk/catalog/100054684302_0x000001) | 計算何時可以停下一台機器保養，而不降低全線產量。Works out when a machine can stop for service without lowering line output. | **已有的想法 Existing idea**：充電時間就是這種空檔。Charging time is such a window. | 研究 study | 搜尋摘要 search summary |
| [Colledani, Magnanini & Tolio, opportunistic maintenance](https://re.public.polimi.it/bitstream/11311/1057621/4/Colledani_Magnanini_Tolio_Final2.pdf) | 下游故障使機器閒置時順便保養，並算出產量好處。年份依檔案確認。Services a machine while a fault downstream leaves it idle and measures the gain. Check the year in the file. | 方法 Method：除了充電，也可趁排隊或無工作時更新。Update also while queueing or idle, not only charging. | 研究 study | 搜尋摘要 search summary |
| [Seizing opportunity: opportunistic maintenance in manufacturing, Chalmers, 2025](https://research.chalmers.se/en/publication/547411) | 這種做法已提出超過半世紀，工廠仍少用；用資料預測汽車線的空檔。Proposed over half a century ago yet still little used; predicts windows on a car line. | 支持 Supports：可作為製造端的回顧引用。A manufacturing-side overview to cite. | 近年 recent | 搜尋摘要 search summary |
| [Prenzel, Hofmann & Steinhorst, real-time reconfiguration for IEC 61499, 2022](https://portal.fis.tum.de/en/publications/real-time-dynamic-reconfiguration-for-iec-61499-2/) · [TUM, updating while running with Erlang](https://mediatum.ub.tum.de/doc/1369736/document.pdf) | 控制器在運轉中換軟體，不必停機；多為原型。Controllers change software while running; mostly prototypes. | **不同路線 Another route**：若機器人能做到，就不需要等充電。If robots could do this, waiting for a charge would be unnecessary. | 研究 study | 搜尋摘要 search summary |
| [Siemens, US 12688027](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12688027) · [US 12591427](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12591427) | 控制器功能不停機升級。12591427 的權利人未確認。Upgrades of controller functions without downtime. The owner of 12591427 is not confirmed. | 先前技術 Prior art：「不停產更新」的說法 the phrase "update without stopping" | 專利 patent | 搜尋摘要 search summary |

## 6. 軟體老化與延遲錯誤 · Software aging and late faults

| 來源 Source | 內容 What it shows | 和我們的關係 Relation to ours | 類型 Kind | 讀到 Read |
|---|---|---|---|---|
| [Huang, Kintala, Kolettis & Fulton, Software Rejuvenation, FTCS 1995](https://search.isc.ac/inventory/49/3335424.htm) | 長時間運轉的軟體會變差，定期重啟可預防；算出何時值得。Long-running software degrades; planned restarts prevent it, and the paper shows when that pays. | 源頭 Origin：延遲錯誤的一種原因。更新本身也會重啟，可能暫時掩蓋老化。One cause of late bugs. An update restarts the robot and may hide aging for a while. | 經典 classic | 搜尋摘要 search summary |
| [Castelli et al.（含 Trivedi）, IBM Journal of R&D](http://bitsavers.informatik.uni-stuttgart.de/pdf/ibm/IBM_Journal_of_Research_and_Development/452/castelli.pdf) | 叢集依時間或預測輪流重啟，可用率明顯提高。Restarting cluster machines in turn, by time or prediction, clearly raises availability. | 方法 Method：輪流停機的可用率公式，可核對 U3。Availability formulas for taking units out in turn could check U3. | 經典 classic | 搜尋摘要 search summary |

## 7. 測試次數與連續檢查 · How many tests, and checking many times

| 來源 Source | 內容 What it shows | 和我們的關係 Relation to ours | 類型 Kind | 讀到 Read |
|---|---|---|---|---|
| Wald, Sequential Tests of Statistical Hypotheses, 1945 | 邊測邊判斷的源頭；標準文件說其方法來自 Wald（[DTIC 報告 report](https://apps.dtic.mil/sti/pdfs/ADA108150.pdf)）。Origin of testing until sure; the standards' plans are derived from it. | T3 的源頭，已提到名字但沒有引用。Origin of T3; named in our notes but not cited. | 經典 classic | 原文**未查證** original not verified |
| [IEC 61124:2023](https://www.vde-verlag.de/iec-normen/preview-pdf/info_iec61124{ed4.0}b.pdf) · [MIL-HDBK-781A 的改進 improvement](https://vufind-test.katalog.k.utb.cz/SummonRecord/FETCH-LOGICAL-c317t-b0a4238acdec12dfcd585b7f535b2cf1c6c2ce7c03d8048289fb2bfdf0398fd03) | 固定失敗率的驗收測試計畫，含有上限的邊測邊判斷。舊版 (2006) 有些計畫的誤判率可差到 2 倍。Acceptance plans for a constant failure rate, including sequential tests with a cap. Some 2006 plans had error rates off by up to 2 times. | **已有做法 Already does it**：T1–T3 有現成標準。T3 已有自訂的 100,000 次上限，但沒有和標準的計畫比較。Standards for T1–T3 exist. T3 has a cap of its own, 100,000 tests, not compared with the standard's plans. | 標準 standard | 搜尋摘要 search summary |
| [Littlewood & Strigini, Validation of Ultrahigh Dependability, CACM 1993](https://openaccess.city.ac.uk/id/eprint/1251/) | 可靠度成長模型、測試和結構模型都無法證明極低的失敗率。Growth models, testing and structural models all fail to prove extremely low failure rates. | 支持 Supports：和已引用的 Butler & Finelli 應一起引用。我們的 0.1% 遠高於這個範圍，還測得出來。Cite with Butler & Finelli. Our 0.1% is far above that range and still testable. | 經典 classic | 搜尋摘要 search summary |
| [Zhao, Salako, Strigini, Robu & Flynn, Assessing Safety-Critical Systems from Operational Testing, 2020](https://arxiv.org/abs/2008.09510) | 把先前的證據保守地加進來，可減少所需測試；用錯會太樂觀。Adds earlier evidence conservatively and can cut testing; done naively it is too optimistic. | 方法 Method：把模擬結果當作實機測試的先前證據。Use simulation results as prior evidence for real tests. | 近年 recent | 搜尋摘要 search summary |
| Goel & Okumoto, IEEE Trans. Reliability, 1979（[模型清單 list of models](https://en.wikipedia.com/wiki/List_of_software_reliability_models)） | 測試中不斷修錯，失敗率隨時間下降。Failure rate falls as faults are found and fixed. | 不同 Differs：我們的每一版失敗率固定。Each of our versions has a fixed rate. | 經典 classic | 只有書目 citation only |
| [Johari, Koomen, Pekelis & Walsh, Always Valid Inference, Operations Research 2022](https://arxiv.org/abs/1512.04922) | 反覆查看會破壞一般檢定；提出隨時看都有效的方法，已用於數十萬次實驗。Repeated looks break ordinary tests; gives a test valid at any time, used in hundreds of thousands of experiments. | **方法比我們好 Better method**：可取代 U4–U8 的每批 1% 門檻。Could replace the 1% limit per check in U4–U8. | 經典 classic | 搜尋摘要 search summary |
| Pocock 1977、O'Brien & Fleming 1979、Lan & DeMets 1983（[教材 course notes, Penn State](https://online.stat.psu.edu/stat509/book/export/html/705)） | 事先定好查看幾次，並分配誤判額度。Fix the number of looks and share out the allowed error. | 方法 Method：我們的批次只有 3 次檢查，正適合。Fits our three checks per rollout well. | 經典 classic | 教材摘要，原文未讀 originals not read |

## 8. 對照組會互相影響 · When the control group is affected too

| 來源 Source | 內容 What it shows | 和我們的關係 Relation to ours | 類型 Kind | 讀到 Read |
|---|---|---|---|---|
| [Johari et al., Experimental Design in Two-Sided Platforms](https://arxiv.org/pdf/2002.05670) · [平台指引 Guidance for Platforms](https://arxiv.org/pdf/2104.12222) | 兩組共用同一批資源時，彼此影響，比較會有偏差。摘要提到偏差可達效果的三分之一到一倍。When both groups share resources, they affect each other and the comparison is biased, by a third to the full size of the effect according to the summary. | **U6、U8 的隱憂 A concern for U6 and U8**：新舊機器人共用道路、充電樁和維修人員。我們只比較每次任務的失敗率，影響較小；若改比產量就會有偏差。Old and new robots share roads, chargers and staff. We compare failures per job, which is less exposed; comparing output would be biased. | 近年 recent | 搜尋摘要 search summary |
| [Holtz et al., Airbnb](https://arxiv.org/pdf/2004.12489) | 改成整群隨機分組可減少偏差，但較難看出差異。Randomising whole groups cuts bias but makes differences harder to see. | 方法 Method：以區域或車隊為單位分組。Group by area or fleet. | 近年 recent | 搜尋摘要 search summary |

## 9. 模擬能不能相信 · Can the simulation be trusted?

| 來源 Source | 內容 What it shows | 和我們的關係 Relation to ours | 類型 Kind | 讀到 Read |
|---|---|---|---|---|
| [Sargent, Verification and Validation of Simulation Models, J. of Simulation 2013](https://ideas.repec.org/a/taf/tjsmxx/v7y2013i1p12-24.html) | 分開檢查概念、程式、輸出和資料。Checks the concept, the program, the output and the data separately. | **我們只做到一部分 We did only part**：W15 核對了程式和公式；沒有真實資料，所以沒有驗證輸出。W15 checked the program against formulas; with no real data the output is not validated. | 經典 classic | 搜尋摘要 search summary |
| [Kleijnen, Strategic directions in V&V, WSC 2000](https://www.informs-sim.org/wsc00papers/009.PDF) | 有現場資料時，如何正確比較模擬和真實輸出；常用的檢定會誤判好模型。How to compare simulated and real output; a common test rejects good models. | 方法 Method：將來有資料時使用。For when data exists. | 經典 classic | 搜尋摘要 search summary |
| [VDI 3633 Blatt 13](https://vdi.de/en/home/vdi-standards/details/vdi-3633-blatt-13-simulation-of-systems-in-materials-handling-logistics-and-production-verification-and-validation)（德文 German） | 物流和生產模擬的驗證指引；查到的是 2023-02 草案。Validation guide for logistics and production simulation; the version seen is a February 2023 draft. | 最貼近我們的領域。The closest to our field. | 標準 standard | 搜尋摘要 search summary |
| [ASME V&V 40-2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6493688) | 模型需要多少證據，看它影響決定多少、錯了後果多大。原本用於醫療器材。How much evidence a model needs depends on its influence on the decision and the harm if wrong. Made for medical devices. | 支持「不可用於實際放行」，並給出判斷方法。Supports "do not use for real release decisions" and gives a way to decide. | 標準 standard | 搜尋摘要 search summary |
| [ISO 23247 數位雙生 digital twin for manufacturing](https://www.iso.org/standard/75066.html) | 製造用數位雙生的架構和名詞。Framework and terms for digital twins in manufacturing. | 我們沒有連到真實設備，**不應自稱數位雙生**。We are not connected to real equipment and **should not call this a digital twin**. | 標準 standard | 搜尋摘要 search summary |
| [Technology-related disruptions in automated warehouses, IJPR 2025](https://www.tandfonline.com/doi/full/10.1080/00207543.2025.2552281) | 回顧自動化倉庫的技術中斷，並指出一次有錯的更新可能影響整個車隊。Reviews technology disruptions in automated warehouses; notes that one flawed update could disrupt a whole fleet. | **支持研究動機 Supports the motivation**：最貼近的回顧。The closest review found. | 回顧 survey | 搜尋摘要 search summary |

## 必須引用 · Must cite

以「不停產更新機器人車隊」的論文來說，審查者會期待這 8 個。The 8 a reviewer would expect for a paper on updating a robot fleet without stopping production.

1. **Crameri et al., Mirage, 2007**：分批更新的源頭。The root of staged updates.
2. **Li et al., Gandalf, 2020**：有實際數字的大規模上線把關。Large-scale rollout checks with measured results.
3. **Johari et al., Always Valid Inference, 2022**（和已有的 Lindon 一起 with Lindon, already cited）：反覆檢查的正確方法。The right way to check repeatedly.
4. **Dumitraș & Narasimhan, 2009**：新舊並存本身就是風險。Mixed versions are a risk in themselves.
5. **Gu, Jin, Guo & Ni, 2017**：製造業的「空檔」研究，是「趁充電更新」的同類。Manufacturing windows, the parent idea of updating at the charger.
6. **UN R156 ＋ ISO 24089**：車隊更新最成熟的規定。The most mature rules for fleet updates.
7. **EU Machinery Regulation 2023/1230**：工廠機器人更新的法律界線，2027-01-20 起適用。The legal limit for factory robots, from 2027-01-20.
8. **Sargent, 2013**：說明模型驗證到哪裡。Says how far the model has been validated.

其次 Next：Littlewood & Strigini 1993、Huang et al. 1995、IEC 61124、Johari et al.（兩組互相影響 shared resources）、IJPR 2025 回顧 review。

## 對我們結論的影響 · Effect on our claims

**2026-12-25 已處理。** 以下保留作為紀錄：「現在」是修改前的句子。**Handled on 2026-12-25.** Kept as a record: "now" shows the text before the change.

**主要結論沒有被推翻，但要加上條件。** No main result is overturned, but conditions are needed.

1. **docs/references/W09-W17.md，W17「對我們結果的提醒」——這句已過時，和更正後的 W17 不符。** This sentence is out of date and disagrees with the corrected W17.
   - 現在 Now: "With all scenarios on, U7 stops 46% of good versions and only 40% of runs finish within 24 hours. It passes every test only on the normal site."
   - 改為 Change to: "With all scenarios on, U7 stops 38.7% of good versions (8.0% during the rollout, 30.7% after it) and 44.0% of runs finish within 24 hours. On the normal site its verdict is unclear." 中文：「U7 在全部情境下停下 38.7% 的好版本（更新中 8.0%、更新後 30.7%），44.0% 的班次在 24 小時內完成；在正常工廠的判定是『不確定』。」數字來自 Figures from results/w17_summary.csv。
2. **REPORT.md，開頭的問題。** The opening answer.
   - 現在 Now: "Very likely on a normal site, though no strategy guarantees it"
   - 改為 Change to: "Very likely on a normal site **in this model, if old and new versions can work side by side**, though no strategy guarantees it" 中文：「在這個模型的正常工廠、而且新舊版能同時運作時，很有機會……」理由 Why：MiR 2.x 要求同一版 requires one version; Dumitraș & Narasimhan。
3. **docs/findings/W08-simulation-gap.md，第 3 節。** Section 3.
   - 現在 Now: "Gated rollout is the only defence that works on all three problem versions whatever the test gap"
   - 改為 Change to: "**Among the defences tested here**, gated rollout is the only one that works on all three problem versions whatever the test gap, **as long as the fault shows as more failures within the watching time**" 中文：「在這裡測過的防線中……而且錯誤要在觀察時間內以失敗次數增加的形式出現。」理由 Why：W17 自己的延遲錯誤就會漏掉 our own late bug gets through (U2, 35.75%); Mirage、Rivian。
4. **docs/findings/W17-update-strategies.md，「限制」。** Limitations.
   - 補一條 Add: "Old and new versions are assumed to work together, and the central fleet software is not updated. Some products require one version for the whole fleet." 中文：「假設新舊版可以並存，也不更新中央管理系統。有些產品要求全車隊同一版。」
   - 補一條 Add: "Each check allows 1% error on its own, and the later checks of U7 and U8 use only the last two hours. No limit is set for the whole rollout." 中文：「每次檢查各允許 1% 誤判，U7、U8 的後續檢查只看最近兩小時；整個流程沒有設定總誤判率。」這可能也是 U8 太晚發現的原因之一，尚未測試。This may be one reason why U8 is slow; not tested.
5. **docs/findings/W07-release-testing.md，T3。** 補充 Add: T3 的 100,000 次上限是自訂的，沒有和現成標準（IEC 61124）的計畫比較。T3's cap of 100,000 tests is our own and was not compared with the plans of the existing standard (IEC 61124).
6. **docs/LIMITATIONS.md。** 「可能太樂觀」補兩條 Add two under "too optimistic"：新舊版不相容 old and new versions clash；法規要求重新評估 the law may require a new assessment。
7. **REPORT.md，「哪些是新的？」** 「趁充電更新……都有既有研究」仍正確，可再加上：製造業的維修空檔研究也是同一個想法。Still right; add that manufacturing work on maintenance windows is the same idea.

## 未查證 · Not verified

| 項目 Item | 情況 Status |
|---|---|
| UN R155、ISO/SAE 21434、RFC 9124 | 查不到摘要，內容不要引用 · no summary seen; do not cite content |
| Wald 1945、Pocock 1977、O'Brien & Fleming 1979 原文 originals | 只透過次級來源看到 · seen only through other sources |
| CRA 附件一 Annex I、ISO 3691-4 對更新的規定 on updates | 沒查到 · not found |
| 機械法規要求保存軟體改動紀錄 5 年 logging software changes for five years | 只有廠商（ABB）說法 · one vendor's reading only |
| balena、Formant、AWS RoboMaker、Azure 的機器人更新功能 robot features | 沒查到或沒查 · not found or not searched |
| 美國國家學院數位雙生報告 National Academies digital twin report, 2024 | 搜尋沒有結果 · no result |
