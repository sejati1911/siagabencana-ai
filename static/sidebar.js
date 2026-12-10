// ====== DATA QUICK PROMPT (ubah di sini saja) ======
const PROMPT_GROUPS = [
  { title: "Panduan Darurat", items: [
    "Apa yang harus saya lakukan saat gempa bumi?",
    "Bagaimana cara menyelamatkan diri dari banjir?",
    "Apa yang harus dilakukan jika terjadi tanah longsor?",
    "Bagaimana cara menghadapi kebakaran di rumah?",
    "Nomor darurat yang dapat dihubungi?",
  ]},
  { title: "Persiapan Bencana", items: [
    "Apa saja isi tas siaga bencana?",
    "Bagaimana cara membuat rencana evakuasi keluarga?",
    "Apa saja perlengkapan darurat yang wajib disiapkan?",
  ]},
  { title: "Edukasi & Simulasi", items: [
    "Buatkan simulasi jika terjadi gempa saat saya di sekolah.",
    "Apa perbedaan mitigasi dan tanggap darurat?",
  ]},
];

const TENTANG_TERRA = `
  <p class="text-sm leading-relaxed text-[#3B4A40]">
    <strong class="text-[#244B38]">Terra AI</strong> merupakan chatbot AI yang dirancang untuk
    memberikan informasi, edukasi, dan panduan umum mengenai kesiapsiagaan bencana.
  </p>

  <div class="mt-4 flex gap-2.5 p-3 rounded-xl bg-red-50 border border-red-200">
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor"
         stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"
         class="w-5 h-5 shrink-0 mt-0.5 text-red-600">
      <path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/>
      <path d="M12 9v4"/><path d="M12 17h.01"/>
    </svg>
    <p class="text-[13px] leading-relaxed text-red-700">
      Informasi yang diberikan oleh Terra AI <strong>tidak menggantikan arahan resmi</strong> dari
      BNPB, BPBD, BMKG, Basarnas, maupun petugas berwenang. Terra AI juga tidak menjamin
      keakuratan informasi kondisi bencana secara <em>real-time</em>.
    </p>
  </div>

  <p class="mt-4 text-sm leading-relaxed text-[#3B4A40]">
    Dalam situasi darurat, selalu utamakan keselamatan diri, ikuti instruksi petugas berwenang,
    dan hubungi layanan darurat terkait di nomor <strong class="text-red-700">112</strong>.
  </p>
  <p class="mt-2 text-sm leading-relaxed text-[#3B4A40]">
    Pengguna diharapkan memverifikasi informasi penting melalui sumber resmi sebelum
    mengambil keputusan.
  </p>

  <div class="mt-6 pt-5 border-t border-[#EEF0EA] text-center">
    <p class="text-lg font-semibold tracking-wide
              bg-gradient-to-r from-[#244B38] to-[#B66B3C] bg-clip-text text-transparent">
      Be Aware, Be Prepared.
    </p>
  </div>
`;

// ====== IKON (garis tipis, seragam) ======
const ikon = (isi, cls = "w-5 h-5") =>
  `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor"
        stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" class="${cls}">${isi}</svg>`;

const IKON = {
  bukaPanel:  ikon('<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M9 3v18"/><path d="m14 9 3 3-3 3"/>'),
  tutupPanel: ikon('<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M9 3v18"/><path d="m16 15-3-3 3-3"/>'),
  info:       ikon('<circle cx="12" cy="12" r="9"/><path d="M12 16v-4"/><path d="M12 8h.01"/>', "w-[18px] h-[18px]"),
  silang:     ikon('<path d="M18 6 6 18"/><path d="m6 6 12 12"/>', "w-[18px] h-[18px]"),
};

// ====== KIRIM QUICK PROMPT ======
function kirimQuickPrompt(teks) {
  if (sedangMenjawab) return;   // tunggu TERRA selesai menjawab
  const input = document.getElementById("pesan");
  input.value = teks;
  kirim();
}

// ====== MEMBUAT SIDEBAR + JENDELA TENTANG ======
function buatSidebar() {
  const grup = PROMPT_GROUPS.map(g => `
    <div class="mb-6">
      <h3 class="px-3 mb-1.5 text-[11px] font-semibold uppercase tracking-wider text-gray-400">${g.title}</h3>
      ${g.items.map(p => `
        <button class="quick-prompt w-full text-left px-3 py-2 rounded-lg text-[13px] leading-snug
                       text-[#3B4A40] hover:bg-[#F3F0E5] hover:text-[#244B38] transition-colors">${p}</button>
      `).join("")}
    </div>
  `).join("");

  document.body.insertAdjacentHTML("afterbegin", `
    <!-- Tombol KELUARKAN sidebar -->
    <button id="sidebarToggle" aria-label="Buka menu" title="Buka menu"
      class="fixed top-4 left-4 z-[1001] w-10 h-10 rounded-lg bg-white border border-[#E5E7E1]
             text-[#244B38] shadow-sm hover:bg-[#F7F7F2] grid place-items-center transition-colors">
      ${IKON.bukaPanel}
    </button>

    <!-- Latar gelap (hanya di HP/tablet) -->
    <div id="sidebarOverlay"
      class="lg:hidden fixed inset-0 z-[1000] bg-black/30 opacity-0 pointer-events-none transition-opacity duration-300"></div>

    <!-- SIDEBAR -->
    <aside id="sidebar" aria-hidden="true"
      class="fixed top-0 left-0 z-[1002] h-dvh w-72 max-w-[85vw] bg-white border-r border-[#E5E7E1]
             shadow-xl lg:shadow-none flex flex-col -translate-x-full transition-transform duration-300">

      <div class="flex items-center gap-2.5 px-4 h-16 border-b border-[#EEF0EA]">
        <img src="Terra.png" alt="TERRA" class="w-8 h-8 rounded-full object-cover bg-[#E3E7DC]">
        <div class="leading-tight">
          <div class="text-[15px] font-semibold text-[#244B38]">TERRA</div>
          <div class="text-xs text-gray-500">Asisten Siaga Bencana</div>
        </div>
        <button id="sidebarClose" aria-label="Tutup menu" title="Sembunyikan menu"
          class="ml-auto w-8 h-8 rounded-lg grid place-items-center text-gray-500
                 hover:bg-gray-100 hover:text-gray-800 transition-colors">
          ${IKON.tutupPanel}
        </button>
      </div>

      <nav class="flex-1 overflow-y-auto px-3 py-5">
        ${grup}
      </nav>

      <div class="border-t border-[#EEF0EA] p-3">
        <button id="tombolTentang"
          class="w-full flex items-center gap-2.5 px-3 py-2.5 rounded-lg text-[13px] text-[#3B4A40]
                 hover:bg-[#F3F0E5] hover:text-[#244B38] transition-colors">
          ${IKON.info}
          <span>Tentang Terra AI</span>
        </button>
      </div>
    </aside>

    <!-- JENDELA TENTANG TERRA -->
    <div id="modalTentang" role="dialog" aria-modal="true" aria-labelledby="judulTentang"
      class="fixed inset-0 z-[1100] hidden items-center justify-center p-4">
      <div data-tutup-modal class="absolute inset-0 bg-black/40 backdrop-blur-sm"></div>

     <div class="relative w-full max-w-md max-h-[90dvh] overflow-y-auto bg-white rounded-2xl shadow-2xl p-6">
        <button data-tutup-modal aria-label="Tutup"
          class="absolute top-3 right-3 w-8 h-8 rounded-lg grid place-items-center text-gray-400
                 hover:bg-gray-100 hover:text-gray-700 transition-colors">
          ${IKON.silang}
        </button>

        <div class="flex items-center gap-3 mb-4">
          <img src="Terra.png" alt="TERRA" class="w-12 h-12 rounded-full object-cover bg-[#E3E7DC]">
          <div>
            <h2 id="judulTentang" class="text-lg font-semibold text-[#244B38]">Tentang Terra AI</h2>
            <p class="text-xs text-gray-500">Asisten Siaga Bencana</p>
          </div>
        </div>

        ${TENTANG_TERRA}

        <button data-tutup-modal
          class="mt-6 w-full py-2.5 rounded-lg bg-[#244B38] hover:bg-[#527A59] text-white
                 text-sm font-medium transition-colors">Tutup</button>
      </div>
    </div>
  `);
}

// ====== LOGIKA ======
function initSidebar() {
  buatSidebar();

  const sidebar = document.getElementById("sidebar");
  const overlay = document.getElementById("sidebarOverlay");
  const toggle  = document.getElementById("sidebarToggle");
  const modal   = document.getElementById("modalTentang");
  const desktop = window.matchMedia("(min-width: 1024px)");

  document.body.classList.add("transition-[padding]", "duration-300");

  // --- Sidebar keluar / masuk ---
  function aturSidebar(buka) {
    sidebar.classList.toggle("-translate-x-full", !buka);
    toggle.classList.toggle("hidden", buka);
    document.body.classList.toggle("lg:pl-72", buka);

    const pakaiOverlay = buka && !desktop.matches;
    overlay.classList.toggle("opacity-0", !pakaiOverlay);
    overlay.classList.toggle("pointer-events-none", !pakaiOverlay);
    sidebar.setAttribute("aria-hidden", String(!buka));
  }

  // --- Jendela Tentang TERRA ---
  const modalTerbuka = () => !modal.classList.contains("hidden");
  function bukaModal() {
    modal.classList.remove("hidden");
    modal.classList.add("flex");
  }
  function tutupModal() {
    modal.classList.add("hidden");
    modal.classList.remove("flex");
  }

  toggle.onclick = () => aturSidebar(true);
  document.getElementById("sidebarClose").onclick = () => aturSidebar(false);
  overlay.onclick = () => aturSidebar(false);

  document.getElementById("tombolTentang").onclick = bukaModal;
  modal.querySelectorAll("[data-tutup-modal]").forEach(el => (el.onclick = tutupModal));

  // Esc: tutup jendela dulu, baru sidebar
  document.addEventListener("keydown", e => {
    if (e.key !== "Escape") return;
    if (modalTerbuka()) tutupModal();
    else aturSidebar(false);
  });

  sidebar.querySelectorAll(".quick-prompt").forEach(btn => {
    btn.onclick = () => {
      kirimQuickPrompt(btn.textContent.trim());
      if (!desktop.matches) aturSidebar(false);
    };
  });

  // Awal: terbuka di desktop, tertutup di HP
  aturSidebar(desktop.matches);
  desktop.addEventListener("change", e => aturSidebar(e.matches));
}

document.addEventListener("DOMContentLoaded", initSidebar);