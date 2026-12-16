// Form çıktısı sayfasındaki "Yazdır" düğmesi. (CSP satır içi betiğe izin vermez;
// bu yüzden ayrı dosyada.)
document.addEventListener("DOMContentLoaded", function () {
  var d = document.getElementById("yazdir");
  if (d) { d.addEventListener("click", function () { window.print(); }); }
});
