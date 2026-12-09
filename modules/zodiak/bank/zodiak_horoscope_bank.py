import hashlib
import requests

from ..ai_client import ask_openrouter, check_ai_quota, get_openrouter_api_key, increment_ai_quota

HOROSCOPE_BANK = {
    "aries": [
        {
            "summary": "Aura Main Character Aries hari ini beneran menyala! Di bawah naungan {moon_phase}, energi lo lagi super sat-set eksekusi ide baru tanpa ragu.",
            "love": "Kalo gebetan ngasih sinyal green flag, gercep sapa duluan! Jangan biarin gengsi bikin lo kehilangan momen emas.",
            "career": "Lo lagi slay banget di tempat kerja/kampus! Tugas tumpuk-tumpuk bisa lo babat habis, cuma jaga emosi pas ada revisi dadakan.",
            "health": "Imbangin energi tinggi lo sama minum air putih yang cukup pas cuaca {weather}. Jangan kebanyakan ngopi pas overthinking.",
        },
        {
            "summary": "Lagi penuh energi positif! Percikan kosmik {moon_phase} menajamkan intuisi Aries buat mengambil peluang emas yang dilewati orang lain.",
            "love": "Cinta tuh butuh aksi nyata, bukan sekadar kode. Kejujuran lo justru bikin doi makin salting hari ini.",
            "career": "Ide berani lo dapet sorotan positif dari atasan/tim. Eksekusi cepat lo jadi kunci kesuksesan proyek hari ini.",
            "health": "Fisik lo butuh penyaluran energi positif! Olahraga kardio atau jalan cepat 20 menit bakal bikin mood lo makin glowing.",
        },
        {
            "summary": "Semangat juang lo lagi di puncak! {moon_phase} membuka jalan buat Aries memimpin perubahan di tengah keraguan sekitar.",
            "love": "Lagi gampang bikin orang tertarik karena aura percaya diri lo meluap-luap. Yang single siap-siap dapet notif chat manis!",
            "career": "Fokus tajam bagaikan laser! Jangan biarkan gangguan kecil memecah konsentrasi Aries yang lagi ngejar target.",
            "health": "Jaga kualitas tidur malam ini, matikan notifikasi HP sejam sebelum tidur biar otak Aries dapet recharge sempurna.",
        },
        {
            "summary": "Vibe Aries hari ini tuh pengennya soft life tapi tetep produktif. {moon_phase} memberikan stabilitas batin yang menenangkan.",
            "love": "Cinta tuh butuh kenyamanan nyata, bukan janji manis fobia FOMO. Kalo doi ngajak makan santai, itu udah momen paling sempurna.",
            "career": "Rezeki dan finansial aman stabil. Fokus kerjaan praktis lo dapet apresiasi tinggi karena hasilnya selalu rapi dan konsisten.",
            "health": "Rehat sejenak dari layar HP, mata lo butuh liat yang hijau-hijau. Suasana {weather} pas banget buat jalan santai di alam terbuka.",
        },
        {
            "summary": "Energi kedamaian lagi melingkupi Aries di bawah {moon_phase}. Keputusan praktis lo hari ini sangat tepat dan membawa keberuntungan.",
            "love": "Sikap setia dan perhatian hangat lo bikin pasangan ngerasa aman banget di samping lo. No drama club!",
            "career": "Ketenangan lo di tengah kekacauan kantor jadi penyelamat tim. Tetep stay in your lane dan selesaikan bagian lo dengan sempurna.",
            "health": "Manjakan tubuh dengan makanan bergizi dan wewangian aromaterapi di kamar biar pikiran lo makin segar.",
        },
        {
            "summary": "Estetika dan kenyamanan jiwa jadi prioritas utama Aries. {moon_phase} mendukung lo merawat diri dan menikmati hasil kerja keras.",
            "love": "Lagi memikat dengan kehangatan alaminya. Senyuman tenang lo sukses bikin seseorang kepikiran semalaman.",
            "career": "Prospek bisnis atau keputusan finansial hari ini berjalan sangat menguntungkan. Manfaatkan intuisi praktis lo.",
            "health": "Stretching otot leher dan pundak yang kaku biar energi tubuh Aries kembali mengalir lancar.",
        },
        {
            "summary": "Social battery Aries lagi diisi penuh! Di bawah {moon_phase}, kemampuan komunikasi lo lagi manis banget buat diskusi cerdas.",
            "love": "Flirting banter lo hari ini gampang banget bikin orang salting! Tapi awas ya, jangan tebar pesona berlebihan biar gak bikin salah paham.",
            "career": "Ide-ide out of the box lo bikin teman se-tim kagum. Cuma inget, beresin dulu satu per satu sebelum nambah beban baru.",
            "health": "Overthinking malam hari tuh musuh utama. Pasang playlist lo-fi tenang terus matiin notifikasi biar tidur lo makin nyenyak pas {weather}.",
        },
        {
            "summary": "Pikiran Aries cepat menyerap informasi baru! {moon_phase} membuka jaringan relasi baru yang sangat menguntungkan buat lo.",
            "love": "Obrolan sama gebetan makin nyambung dan berasa punya frekuensi sama. Waktunya buka topik impian masa depan!",
            "career": "Komunikasi profesional lo dapet nilai A+! Presentasi atau diskusi kerjaan berjalan sangat mulus dan menyenangkan.",
            "health": "Jangan lupa minum air putih saat asyik ngobrol atau mengetik. Dehidrasi bisa bikin konsentrasi Aries menurun.",
        },
        {
            "summary": "Daya imajinasi dan fleksibilitas Aries lagi memuncak. Tidak ada masalah yang gak bisa lo selesaikan dengan kelincahan bicara.",
            "love": "Humor cerdas lo jadi magnet utama. Yang single siap-siap kebanjiran balasan story dari kawan lama.",
            "career": "Kemampuan multitasking Aries lagi teruji hebat. Manfaatkan momentum ini buat menyelesaikan tugas administrasi tertunda.",
            "health": "Lakukan olahraga ringan yang menyenangkan seperti jalan santai sambil mendengarkan podcast favorit.",
        },
        {
            "summary": "Fase emosional Aries hari ini tuh melow tapi estetik pas {moon_phase}. Intuisi lo lagi tajem banget buat ngerasain siapa yang tulus.",
            "love": "Tunjukkan rasa bangga dan kasih sayang hangat pada pasangan. Momen romantis manis bakal tercipta malam ini.",
            "career": "Leader vibe lo terpancar jelas. Presentasi atau pitching ide lo bakal diterima hangat, yang penting tetep humble.",
            "health": "Self-care is a must! Bikin seduhan teh hangat pas cuaca {weather} atau dengerin lagu favorit biar emosi lo rilis.",
        },
    ],
    "taurus": [
        {
            "summary": "Aura Main Character Taurus hari ini beneran menyala! Di bawah naungan {moon_phase}, energi lo lagi super sat-set eksekusi ide baru tanpa ragu.",
            "love": "Kalo gebetan ngasih sinyal green flag, gercep sapa duluan! Jangan biarin gengsi bikin lo kehilangan momen emas.",
            "career": "Lo lagi slay banget di tempat kerja/kampus! Tugas tumpuk-tumpuk bisa lo babat habis, cuma jaga emosi pas ada revisi dadakan.",
            "health": "Imbangin energi tinggi lo sama minum air putih yang cukup pas cuaca {weather}. Jangan kebanyakan ngopi pas overthinking.",
        },
        {
            "summary": "Lagi penuh energi positif! Percikan kosmik {moon_phase} menajamkan intuisi Taurus buat mengambil peluang emas yang dilewati orang lain.",
            "love": "Cinta tuh butuh aksi nyata, bukan sekadar kode. Kejujuran lo justru bikin doi makin salting hari ini.",
            "career": "Ide berani lo dapet sorotan positif dari atasan/tim. Eksekusi cepat lo jadi kunci kesuksesan proyek hari ini.",
            "health": "Fisik lo butuh penyaluran energi positif! Olahraga kardio atau jalan cepat 20 menit bakal bikin mood lo makin glowing.",
        },
        {
            "summary": "Semangat juang lo lagi di puncak! {moon_phase} membuka jalan buat Taurus memimpin perubahan di tengah keraguan sekitar.",
            "love": "Lagi gampang bikin orang tertarik karena aura percaya diri lo meluap-luap. Yang single siap-siap dapet notif chat manis!",
            "career": "Fokus tajam bagaikan laser! Jangan biarkan gangguan kecil memecah konsentrasi Taurus yang lagi ngejar target.",
            "health": "Jaga kualitas tidur malam ini, matikan notifikasi HP sejam sebelum tidur biar otak Taurus dapet recharge sempurna.",
        },
        {
            "summary": "Vibe Taurus hari ini tuh pengennya soft life tapi tetep produktif. {moon_phase} memberikan stabilitas batin yang menenangkan.",
            "love": "Cinta tuh butuh kenyamanan nyata, bukan janji manis fobia FOMO. Kalo doi ngajak makan santai, itu udah momen paling sempurna.",
            "career": "Rezeki dan finansial aman stabil. Fokus kerjaan praktis lo dapet apresiasi tinggi karena hasilnya selalu rapi dan konsisten.",
            "health": "Rehat sejenak dari layar HP, mata lo butuh liat yang hijau-hijau. Suasana {weather} pas banget buat jalan santai di alam terbuka.",
        },
        {
            "summary": "Energi kedamaian lagi melingkupi Taurus di bawah {moon_phase}. Keputusan praktis lo hari ini sangat tepat dan membawa keberuntungan.",
            "love": "Sikap setia dan perhatian hangat lo bikin pasangan ngerasa aman banget di samping lo. No drama club!",
            "career": "Ketenangan lo di tengah kekacauan kantor jadi penyelamat tim. Tetep stay in your lane dan selesaikan bagian lo dengan sempurna.",
            "health": "Manjakan tubuh dengan makanan bergizi dan wewangian aromaterapi di kamar biar pikiran lo makin segar.",
        },
        {
            "summary": "Estetika dan kenyamanan jiwa jadi prioritas utama Taurus. {moon_phase} mendukung lo merawat diri dan menikmati hasil kerja keras.",
            "love": "Lagi memikat dengan kehangatan alaminya. Senyuman tenang lo sukses bikin seseorang kepikiran semalaman.",
            "career": "Prospek bisnis atau keputusan finansial hari ini berjalan sangat menguntungkan. Manfaatkan intuisi praktis lo.",
            "health": "Stretching otot leher dan pundak yang kaku biar energi tubuh Taurus kembali mengalir lancar.",
        },
        {
            "summary": "Social battery Taurus lagi diisi penuh! Di bawah {moon_phase}, kemampuan komunikasi lo lagi manis banget buat diskusi cerdas.",
            "love": "Flirting banter lo hari ini gampang banget bikin orang salting! Tapi awas ya, jangan tebar pesona berlebihan biar gak bikin salah paham.",
            "career": "Ide-ide out of the box lo bikin teman se-tim kagum. Cuma inget, beresin dulu satu per satu sebelum nambah beban baru.",
            "health": "Overthinking malam hari tuh musuh utama. Pasang playlist lo-fi tenang terus matiin notifikasi biar tidur lo makin nyenyak pas {weather}.",
        },
        {
            "summary": "Pikiran Taurus cepat menyerap informasi baru! {moon_phase} membuka jaringan relasi baru yang sangat menguntungkan buat lo.",
            "love": "Obrolan sama gebetan makin nyambung dan berasa punya frekuensi sama. Waktunya buka topik impian masa depan!",
            "career": "Komunikasi profesional lo dapet nilai A+! Presentasi atau diskusi kerjaan berjalan sangat mulus dan menyenangkan.",
            "health": "Jangan lupa minum air putih saat asyik ngobrol atau mengetik. Dehidrasi bisa bikin konsentrasi Taurus menurun.",
        },
        {
            "summary": "Daya imajinasi dan fleksibilitas Taurus lagi memuncak. Tidak ada masalah yang gak bisa lo selesaikan dengan kelincahan bicara.",
            "love": "Humor cerdas lo jadi magnet utama. Yang single siap-siap kebanjiran balasan story dari kawan lama.",
            "career": "Kemampuan multitasking Taurus lagi teruji hebat. Manfaatkan momentum ini buat menyelesaikan tugas administrasi tertunda.",
            "health": "Lakukan olahraga ringan yang menyenangkan seperti jalan santai sambil mendengarkan podcast favorit.",
        },
        {
            "summary": "Fase emosional Taurus hari ini tuh melow tapi estetik pas {moon_phase}. Intuisi lo lagi tajem banget buat ngerasain siapa yang tulus.",
            "love": "Tunjukkan rasa bangga dan kasih sayang hangat pada pasangan. Momen romantis manis bakal tercipta malam ini.",
            "career": "Leader vibe lo terpancar jelas. Presentasi atau pitching ide lo bakal diterima hangat, yang penting tetep humble.",
            "health": "Self-care is a must! Bikin seduhan teh hangat pas cuaca {weather} atau dengerin lagu favorit biar emosi lo rilis.",
        },
    ],
    "gemini": [
        {
            "summary": "Aura Main Character Gemini hari ini beneran menyala! Di bawah naungan {moon_phase}, energi lo lagi super sat-set eksekusi ide baru tanpa ragu.",
            "love": "Kalo gebetan ngasih sinyal green flag, gercep sapa duluan! Jangan biarin gengsi bikin lo kehilangan momen emas.",
            "career": "Lo lagi slay banget di tempat kerja/kampus! Tugas tumpuk-tumpuk bisa lo babat habis, cuma jaga emosi pas ada revisi dadakan.",
            "health": "Imbangin energi tinggi lo sama minum air putih yang cukup pas cuaca {weather}. Jangan kebanyakan ngopi pas overthinking.",
        },
        {
            "summary": "Lagi penuh energi positif! Percikan kosmik {moon_phase} menajamkan intuisi Gemini buat mengambil peluang emas yang dilewati orang lain.",
            "love": "Cinta tuh butuh aksi nyata, bukan sekadar kode. Kejujuran lo justru bikin doi makin salting hari ini.",
            "career": "Ide berani lo dapet sorotan positif dari atasan/tim. Eksekusi cepat lo jadi kunci kesuksesan proyek hari ini.",
            "health": "Fisik lo butuh penyaluran energi positif! Olahraga kardio atau jalan cepat 20 menit bakal bikin mood lo makin glowing.",
        },
        {
            "summary": "Semangat juang lo lagi di puncak! {moon_phase} membuka jalan buat Gemini memimpin perubahan di tengah keraguan sekitar.",
            "love": "Lagi gampang bikin orang tertarik karena aura percaya diri lo meluap-luap. Yang single siap-siap dapet notif chat manis!",
            "career": "Fokus tajam bagaikan laser! Jangan biarkan gangguan kecil memecah konsentrasi Gemini yang lagi ngejar target.",
            "health": "Jaga kualitas tidur malam ini, matikan notifikasi HP sejam sebelum tidur biar otak Gemini dapet recharge sempurna.",
        },
        {
            "summary": "Vibe Gemini hari ini tuh pengennya soft life tapi tetep produktif. {moon_phase} memberikan stabilitas batin yang menenangkan.",
            "love": "Cinta tuh butuh kenyamanan nyata, bukan janji manis fobia FOMO. Kalo doi ngajak makan santai, itu udah momen paling sempurna.",
            "career": "Rezeki dan finansial aman stabil. Fokus kerjaan praktis lo dapet apresiasi tinggi karena hasilnya selalu rapi dan konsisten.",
            "health": "Rehat sejenak dari layar HP, mata lo butuh liat yang hijau-hijau. Suasana {weather} pas banget buat jalan santai di alam terbuka.",
        },
        {
            "summary": "Energi kedamaian lagi melingkupi Gemini di bawah {moon_phase}. Keputusan praktis lo hari ini sangat tepat dan membawa keberuntungan.",
            "love": "Sikap setia dan perhatian hangat lo bikin pasangan ngerasa aman banget di samping lo. No drama club!",
            "career": "Ketenangan lo di tengah kekacauan kantor jadi penyelamat tim. Tetep stay in your lane dan selesaikan bagian lo dengan sempurna.",
            "health": "Manjakan tubuh dengan makanan bergizi dan wewangian aromaterapi di kamar biar pikiran lo makin segar.",
        },
        {
            "summary": "Estetika dan kenyamanan jiwa jadi prioritas utama Gemini. {moon_phase} mendukung lo merawat diri dan menikmati hasil kerja keras.",
            "love": "Lagi memikat dengan kehangatan alaminya. Senyuman tenang lo sukses bikin seseorang kepikiran semalaman.",
            "career": "Prospek bisnis atau keputusan finansial hari ini berjalan sangat menguntungkan. Manfaatkan intuisi praktis lo.",
            "health": "Stretching otot leher dan pundak yang kaku biar energi tubuh Gemini kembali mengalir lancar.",
        },
        {
            "summary": "Social battery Gemini lagi diisi penuh! Di bawah {moon_phase}, kemampuan komunikasi lo lagi manis banget buat diskusi cerdas.",
            "love": "Flirting banter lo hari ini gampang banget bikin orang salting! Tapi awas ya, jangan tebar pesona berlebihan biar gak bikin salah paham.",
            "career": "Ide-ide out of the box lo bikin teman se-tim kagum. Cuma inget, beresin dulu satu per satu sebelum nambah beban baru.",
            "health": "Overthinking malam hari tuh musuh utama. Pasang playlist lo-fi tenang terus matiin notifikasi biar tidur lo makin nyenyak pas {weather}.",
        },
        {
            "summary": "Pikiran Gemini cepat menyerap informasi baru! {moon_phase} membuka jaringan relasi baru yang sangat menguntungkan buat lo.",
            "love": "Obrolan sama gebetan makin nyambung dan berasa punya frekuensi sama. Waktunya buka topik impian masa depan!",
            "career": "Komunikasi profesional lo dapet nilai A+! Presentasi atau diskusi kerjaan berjalan sangat mulus dan menyenangkan.",
            "health": "Jangan lupa minum air putih saat asyik ngobrol atau mengetik. Dehidrasi bisa bikin konsentrasi Gemini menurun.",
        },
        {
            "summary": "Daya imajinasi dan fleksibilitas Gemini lagi memuncak. Tidak ada masalah yang gak bisa lo selesaikan dengan kelincahan bicara.",
            "love": "Humor cerdas lo jadi magnet utama. Yang single siap-siap kebanjiran balasan story dari kawan lama.",
            "career": "Kemampuan multitasking Gemini lagi teruji hebat. Manfaatkan momentum ini buat menyelesaikan tugas administrasi tertunda.",
            "health": "Lakukan olahraga ringan yang menyenangkan seperti jalan santai sambil mendengarkan podcast favorit.",
        },
        {
            "summary": "Fase emosional Gemini hari ini tuh melow tapi estetik pas {moon_phase}. Intuisi lo lagi tajem banget buat ngerasain siapa yang tulus.",
            "love": "Tunjukkan rasa bangga dan kasih sayang hangat pada pasangan. Momen romantis manis bakal tercipta malam ini.",
            "career": "Leader vibe lo terpancar jelas. Presentasi atau pitching ide lo bakal diterima hangat, yang penting tetep humble.",
            "health": "Self-care is a must! Bikin seduhan teh hangat pas cuaca {weather} atau dengerin lagu favorit biar emosi lo rilis.",
        },
    ],
    "cancer": [
        {
            "summary": "Aura Main Character Cancer hari ini beneran menyala! Di bawah naungan {moon_phase}, energi lo lagi super sat-set eksekusi ide baru tanpa ragu.",
            "love": "Kalo gebetan ngasih sinyal green flag, gercep sapa duluan! Jangan biarin gengsi bikin lo kehilangan momen emas.",
            "career": "Lo lagi slay banget di tempat kerja/kampus! Tugas tumpuk-tumpuk bisa lo babat habis, cuma jaga emosi pas ada revisi dadakan.",
            "health": "Imbangin energi tinggi lo sama minum air putih yang cukup pas cuaca {weather}. Jangan kebanyakan ngopi pas overthinking.",
        },
        {
            "summary": "Lagi penuh energi positif! Percikan kosmik {moon_phase} menajamkan intuisi Cancer buat mengambil peluang emas yang dilewati orang lain.",
            "love": "Cinta tuh butuh aksi nyata, bukan sekadar kode. Kejujuran lo justru bikin doi makin salting hari ini.",
            "career": "Ide berani lo dapet sorotan positif dari atasan/tim. Eksekusi cepat lo jadi kunci kesuksesan proyek hari ini.",
            "health": "Fisik lo butuh penyaluran energi positif! Olahraga kardio atau jalan cepat 20 menit bakal bikin mood lo makin glowing.",
        },
        {
            "summary": "Semangat juang lo lagi di puncak! {moon_phase} membuka jalan buat Cancer memimpin perubahan di tengah keraguan sekitar.",
            "love": "Lagi gampang bikin orang tertarik karena aura percaya diri lo meluap-luap. Yang single siap-siap dapet notif chat manis!",
            "career": "Fokus tajam bagaikan laser! Jangan biarkan gangguan kecil memecah konsentrasi Cancer yang lagi ngejar target.",
            "health": "Jaga kualitas tidur malam ini, matikan notifikasi HP sejam sebelum tidur biar otak Cancer dapet recharge sempurna.",
        },
        {
            "summary": "Vibe Cancer hari ini tuh pengennya soft life tapi tetep produktif. {moon_phase} memberikan stabilitas batin yang menenangkan.",
            "love": "Cinta tuh butuh kenyamanan nyata, bukan janji manis fobia FOMO. Kalo doi ngajak makan santai, itu udah momen paling sempurna.",
            "career": "Rezeki dan finansial aman stabil. Fokus kerjaan praktis lo dapet apresiasi tinggi karena hasilnya selalu rapi dan konsisten.",
            "health": "Rehat sejenak dari layar HP, mata lo butuh liat yang hijau-hijau. Suasana {weather} pas banget buat jalan santai di alam terbuka.",
        },
        {
            "summary": "Energi kedamaian lagi melingkupi Cancer di bawah {moon_phase}. Keputusan praktis lo hari ini sangat tepat dan membawa keberuntungan.",
            "love": "Sikap setia dan perhatian hangat lo bikin pasangan ngerasa aman banget di samping lo. No drama club!",
            "career": "Ketenangan lo di tengah kekacauan kantor jadi penyelamat tim. Tetep stay in your lane dan selesaikan bagian lo dengan sempurna.",
            "health": "Manjakan tubuh dengan makanan bergizi dan wewangian aromaterapi di kamar biar pikiran lo makin segar.",
        },
        {
            "summary": "Estetika dan kenyamanan jiwa jadi prioritas utama Cancer. {moon_phase} mendukung lo merawat diri dan menikmati hasil kerja keras.",
            "love": "Lagi memikat dengan kehangatan alaminya. Senyuman tenang lo sukses bikin seseorang kepikiran semalaman.",
            "career": "Prospek bisnis atau keputusan finansial hari ini berjalan sangat menguntungkan. Manfaatkan intuisi praktis lo.",
            "health": "Stretching otot leher dan pundak yang kaku biar energi tubuh Cancer kembali mengalir lancar.",
        },
        {
            "summary": "Social battery Cancer lagi diisi penuh! Di bawah {moon_phase}, kemampuan komunikasi lo lagi manis banget buat diskusi cerdas.",
            "love": "Flirting banter lo hari ini gampang banget bikin orang salting! Tapi awas ya, jangan tebar pesona berlebihan biar gak bikin salah paham.",
            "career": "Ide-ide out of the box lo bikin teman se-tim kagum. Cuma inget, beresin dulu satu per satu sebelum nambah beban baru.",
            "health": "Overthinking malam hari tuh musuh utama. Pasang playlist lo-fi tenang terus matiin notifikasi biar tidur lo makin nyenyak pas {weather}.",
        },
        {
            "summary": "Pikiran Cancer cepat menyerap informasi baru! {moon_phase} membuka jaringan relasi baru yang sangat menguntungkan buat lo.",
            "love": "Obrolan sama gebetan makin nyambung dan berasa punya frekuensi sama. Waktunya buka topik impian masa depan!",
            "career": "Komunikasi profesional lo dapet nilai A+! Presentasi atau diskusi kerjaan berjalan sangat mulus dan menyenangkan.",
            "health": "Jangan lupa minum air putih saat asyik ngobrol atau mengetik. Dehidrasi bisa bikin konsentrasi Cancer menurun.",
        },
        {
            "summary": "Daya imajinasi dan fleksibilitas Cancer lagi memuncak. Tidak ada masalah yang gak bisa lo selesaikan dengan kelincahan bicara.",
            "love": "Humor cerdas lo jadi magnet utama. Yang single siap-siap kebanjiran balasan story dari kawan lama.",
            "career": "Kemampuan multitasking Cancer lagi teruji hebat. Manfaatkan momentum ini buat menyelesaikan tugas administrasi tertunda.",
            "health": "Lakukan olahraga ringan yang menyenangkan seperti jalan santai sambil mendengarkan podcast favorit.",
        },
        {
            "summary": "Fase emosional Cancer hari ini tuh melow tapi estetik pas {moon_phase}. Intuisi lo lagi tajem banget buat ngerasain siapa yang tulus.",
            "love": "Tunjukkan rasa bangga dan kasih sayang hangat pada pasangan. Momen romantis manis bakal tercipta malam ini.",
            "career": "Leader vibe lo terpancar jelas. Presentasi atau pitching ide lo bakal diterima hangat, yang penting tetep humble.",
            "health": "Self-care is a must! Bikin seduhan teh hangat pas cuaca {weather} atau dengerin lagu favorit biar emosi lo rilis.",
        },
    ],
    "leo": [
        {
            "summary": "Aura Main Character Leo hari ini beneran menyala! Di bawah naungan {moon_phase}, energi lo lagi super sat-set eksekusi ide baru tanpa ragu.",
            "love": "Kalo gebetan ngasih sinyal green flag, gercep sapa duluan! Jangan biarin gengsi bikin lo kehilangan momen emas.",
            "career": "Lo lagi slay banget di tempat kerja/kampus! Tugas tumpuk-tumpuk bisa lo babat habis, cuma jaga emosi pas ada revisi dadakan.",
            "health": "Imbangin energi tinggi lo sama minum air putih yang cukup pas cuaca {weather}. Jangan kebanyakan ngopi pas overthinking.",
        },
        {
            "summary": "Lagi penuh energi positif! Percikan kosmik {moon_phase} menajamkan intuisi Leo buat mengambil peluang emas yang dilewati orang lain.",
            "love": "Cinta tuh butuh aksi nyata, bukan sekadar kode. Kejujuran lo justru bikin doi makin salting hari ini.",
            "career": "Ide berani lo dapet sorotan positif dari atasan/tim. Eksekusi cepat lo jadi kunci kesuksesan proyek hari ini.",
            "health": "Fisik lo butuh penyaluran energi positif! Olahraga kardio atau jalan cepat 20 menit bakal bikin mood lo makin glowing.",
        },
        {
            "summary": "Semangat juang lo lagi di puncak! {moon_phase} membuka jalan buat Leo memimpin perubahan di tengah keraguan sekitar.",
            "love": "Lagi gampang bikin orang tertarik karena aura percaya diri lo meluap-luap. Yang single siap-siap dapet notif chat manis!",
            "career": "Fokus tajam bagaikan laser! Jangan biarkan gangguan kecil memecah konsentrasi Leo yang lagi ngejar target.",
            "health": "Jaga kualitas tidur malam ini, matikan notifikasi HP sejam sebelum tidur biar otak Leo dapet recharge sempurna.",
        },
        {
            "summary": "Vibe Leo hari ini tuh pengennya soft life tapi tetep produktif. {moon_phase} memberikan stabilitas batin yang menenangkan.",
            "love": "Cinta tuh butuh kenyamanan nyata, bukan janji manis fobia FOMO. Kalo doi ngajak makan santai, itu udah momen paling sempurna.",
            "career": "Rezeki dan finansial aman stabil. Fokus kerjaan praktis lo dapet apresiasi tinggi karena hasilnya selalu rapi dan konsisten.",
            "health": "Rehat sejenak dari layar HP, mata lo butuh liat yang hijau-hijau. Suasana {weather} pas banget buat jalan santai di alam terbuka.",
        },
        {
            "summary": "Energi kedamaian lagi melingkupi Leo di bawah {moon_phase}. Keputusan praktis lo hari ini sangat tepat dan membawa keberuntungan.",
            "love": "Sikap setia dan perhatian hangat lo bikin pasangan ngerasa aman banget di samping lo. No drama club!",
            "career": "Ketenangan lo di tengah kekacauan kantor jadi penyelamat tim. Tetep stay in your lane dan selesaikan bagian lo dengan sempurna.",
            "health": "Manjakan tubuh dengan makanan bergizi dan wewangian aromaterapi di kamar biar pikiran lo makin segar.",
        },
        {
            "summary": "Estetika dan kenyamanan jiwa jadi prioritas utama Leo. {moon_phase} mendukung lo merawat diri dan menikmati hasil kerja keras.",
            "love": "Lagi memikat dengan kehangatan alaminya. Senyuman tenang lo sukses bikin seseorang kepikiran semalaman.",
            "career": "Prospek bisnis atau keputusan finansial hari ini berjalan sangat menguntungkan. Manfaatkan intuisi praktis lo.",
            "health": "Stretching otot leher dan pundak yang kaku biar energi tubuh Leo kembali mengalir lancar.",
        },
        {
            "summary": "Social battery Leo lagi diisi penuh! Di bawah {moon_phase}, kemampuan komunikasi lo lagi manis banget buat diskusi cerdas.",
            "love": "Flirting banter lo hari ini gampang banget bikin orang salting! Tapi awas ya, jangan tebar pesona berlebihan biar gak bikin salah paham.",
            "career": "Ide-ide out of the box lo bikin teman se-tim kagum. Cuma inget, beresin dulu satu per satu sebelum nambah beban baru.",
            "health": "Overthinking malam hari tuh musuh utama. Pasang playlist lo-fi tenang terus matiin notifikasi biar tidur lo makin nyenyak pas {weather}.",
        },
        {
            "summary": "Pikiran Leo cepat menyerap informasi baru! {moon_phase} membuka jaringan relasi baru yang sangat menguntungkan buat lo.",
            "love": "Obrolan sama gebetan makin nyambung dan berasa punya frekuensi sama. Waktunya buka topik impian masa depan!",
            "career": "Komunikasi profesional lo dapet nilai A+! Presentasi atau diskusi kerjaan berjalan sangat mulus dan menyenangkan.",
            "health": "Jangan lupa minum air putih saat asyik ngobrol atau mengetik. Dehidrasi bisa bikin konsentrasi Leo menurun.",
        },
        {
            "summary": "Daya imajinasi dan fleksibilitas Leo lagi memuncak. Tidak ada masalah yang gak bisa lo selesaikan dengan kelincahan bicara.",
            "love": "Humor cerdas lo jadi magnet utama. Yang single siap-siap kebanjiran balasan story dari kawan lama.",
            "career": "Kemampuan multitasking Leo lagi teruji hebat. Manfaatkan momentum ini buat menyelesaikan tugas administrasi tertunda.",
            "health": "Lakukan olahraga ringan yang menyenangkan seperti jalan santai sambil mendengarkan podcast favorit.",
        },
        {
            "summary": "Fase emosional Leo hari ini tuh melow tapi estetik pas {moon_phase}. Intuisi lo lagi tajem banget buat ngerasain siapa yang tulus.",
            "love": "Tunjukkan rasa bangga dan kasih sayang hangat pada pasangan. Momen romantis manis bakal tercipta malam ini.",
            "career": "Leader vibe lo terpancar jelas. Presentasi atau pitching ide lo bakal diterima hangat, yang penting tetep humble.",
            "health": "Self-care is a must! Bikin seduhan teh hangat pas cuaca {weather} atau dengerin lagu favorit biar emosi lo rilis.",
        },
    ],
    "virgo": [
        {
            "summary": "Aura Main Character Virgo hari ini beneran menyala! Di bawah naungan {moon_phase}, energi lo lagi super sat-set eksekusi ide baru tanpa ragu.",
            "love": "Kalo gebetan ngasih sinyal green flag, gercep sapa duluan! Jangan biarin gengsi bikin lo kehilangan momen emas.",
            "career": "Lo lagi slay banget di tempat kerja/kampus! Tugas tumpuk-tumpuk bisa lo babat habis, cuma jaga emosi pas ada revisi dadakan.",
            "health": "Imbangin energi tinggi lo sama minum air putih yang cukup pas cuaca {weather}. Jangan kebanyakan ngopi pas overthinking.",
        },
        {
            "summary": "Lagi penuh energi positif! Percikan kosmik {moon_phase} menajamkan intuisi Virgo buat mengambil peluang emas yang dilewati orang lain.",
            "love": "Cinta tuh butuh aksi nyata, bukan sekadar kode. Kejujuran lo justru bikin doi makin salting hari ini.",
            "career": "Ide berani lo dapet sorotan positif dari atasan/tim. Eksekusi cepat lo jadi kunci kesuksesan proyek hari ini.",
            "health": "Fisik lo butuh penyaluran energi positif! Olahraga kardio atau jalan cepat 20 menit bakal bikin mood lo makin glowing.",
        },
        {
            "summary": "Semangat juang lo lagi di puncak! {moon_phase} membuka jalan buat Virgo memimpin perubahan di tengah keraguan sekitar.",
            "love": "Lagi gampang bikin orang tertarik karena aura percaya diri lo meluap-luap. Yang single siap-siap dapet notif chat manis!",
            "career": "Fokus tajam bagaikan laser! Jangan biarkan gangguan kecil memecah konsentrasi Virgo yang lagi ngejar target.",
            "health": "Jaga kualitas tidur malam ini, matikan notifikasi HP sejam sebelum tidur biar otak Virgo dapet recharge sempurna.",
        },
        {
            "summary": "Vibe Virgo hari ini tuh pengennya soft life tapi tetep produktif. {moon_phase} memberikan stabilitas batin yang menenangkan.",
            "love": "Cinta tuh butuh kenyamanan nyata, bukan janji manis fobia FOMO. Kalo doi ngajak makan santai, itu udah momen paling sempurna.",
            "career": "Rezeki dan finansial aman stabil. Fokus kerjaan praktis lo dapet apresiasi tinggi karena hasilnya selalu rapi dan konsisten.",
            "health": "Rehat sejenak dari layar HP, mata lo butuh liat yang hijau-hijau. Suasana {weather} pas banget buat jalan santai di alam terbuka.",
        },
        {
            "summary": "Energi kedamaian lagi melingkupi Virgo di bawah {moon_phase}. Keputusan praktis lo hari ini sangat tepat dan membawa keberuntungan.",
            "love": "Sikap setia dan perhatian hangat lo bikin pasangan ngerasa aman banget di samping lo. No drama club!",
            "career": "Ketenangan lo di tengah kekacauan kantor jadi penyelamat tim. Tetep stay in your lane dan selesaikan bagian lo dengan sempurna.",
            "health": "Manjakan tubuh dengan makanan bergizi dan wewangian aromaterapi di kamar biar pikiran lo makin segar.",
        },
        {
            "summary": "Estetika dan kenyamanan jiwa jadi prioritas utama Virgo. {moon_phase} mendukung lo merawat diri dan menikmati hasil kerja keras.",
            "love": "Lagi memikat dengan kehangatan alaminya. Senyuman tenang lo sukses bikin seseorang kepikiran semalaman.",
            "career": "Prospek bisnis atau keputusan finansial hari ini berjalan sangat menguntungkan. Manfaatkan intuisi praktis lo.",
            "health": "Stretching otot leher dan pundak yang kaku biar energi tubuh Virgo kembali mengalir lancar.",
        },
        {
            "summary": "Social battery Virgo lagi diisi penuh! Di bawah {moon_phase}, kemampuan komunikasi lo lagi manis banget buat diskusi cerdas.",
            "love": "Flirting banter lo hari ini gampang banget bikin orang salting! Tapi awas ya, jangan tebar pesona berlebihan biar gak bikin salah paham.",
            "career": "Ide-ide out of the box lo bikin teman se-tim kagum. Cuma inget, beresin dulu satu per satu sebelum nambah beban baru.",
            "health": "Overthinking malam hari tuh musuh utama. Pasang playlist lo-fi tenang terus matiin notifikasi biar tidur lo makin nyenyak pas {weather}.",
        },
        {
            "summary": "Pikiran Virgo cepat menyerap informasi baru! {moon_phase} membuka jaringan relasi baru yang sangat menguntungkan buat lo.",
            "love": "Obrolan sama gebetan makin nyambung dan berasa punya frekuensi sama. Waktunya buka topik impian masa depan!",
            "career": "Komunikasi profesional lo dapet nilai A+! Presentasi atau diskusi kerjaan berjalan sangat mulus dan menyenangkan.",
            "health": "Jangan lupa minum air putih saat asyik ngobrol atau mengetik. Dehidrasi bisa bikin konsentrasi Virgo menurun.",
        },
        {
            "summary": "Daya imajinasi dan fleksibilitas Virgo lagi memuncak. Tidak ada masalah yang gak bisa lo selesaikan dengan kelincahan bicara.",
            "love": "Humor cerdas lo jadi magnet utama. Yang single siap-siap kebanjiran balasan story dari kawan lama.",
            "career": "Kemampuan multitasking Virgo lagi teruji hebat. Manfaatkan momentum ini buat menyelesaikan tugas administrasi tertunda.",
            "health": "Lakukan olahraga ringan yang menyenangkan seperti jalan santai sambil mendengarkan podcast favorit.",
        },
        {
            "summary": "Fase emosional Virgo hari ini tuh melow tapi estetik pas {moon_phase}. Intuisi lo lagi tajem banget buat ngerasain siapa yang tulus.",
            "love": "Tunjukkan rasa bangga dan kasih sayang hangat pada pasangan. Momen romantis manis bakal tercipta malam ini.",
            "career": "Leader vibe lo terpancar jelas. Presentasi atau pitching ide lo bakal diterima hangat, yang penting tetep humble.",
            "health": "Self-care is a must! Bikin seduhan teh hangat pas cuaca {weather} atau dengerin lagu favorit biar emosi lo rilis.",
        },
    ],
    "libra": [
        {
            "summary": "Aura Main Character Libra hari ini beneran menyala! Di bawah naungan {moon_phase}, energi lo lagi super sat-set eksekusi ide baru tanpa ragu.",
            "love": "Kalo gebetan ngasih sinyal green flag, gercep sapa duluan! Jangan biarin gengsi bikin lo kehilangan momen emas.",
            "career": "Lo lagi slay banget di tempat kerja/kampus! Tugas tumpuk-tumpuk bisa lo babat habis, cuma jaga emosi pas ada revisi dadakan.",
            "health": "Imbangin energi tinggi lo sama minum air putih yang cukup pas cuaca {weather}. Jangan kebanyakan ngopi pas overthinking.",
        },
        {
            "summary": "Lagi penuh energi positif! Percikan kosmik {moon_phase} menajamkan intuisi Libra buat mengambil peluang emas yang dilewati orang lain.",
            "love": "Cinta tuh butuh aksi nyata, bukan sekadar kode. Kejujuran lo justru bikin doi makin salting hari ini.",
            "career": "Ide berani lo dapet sorotan positif dari atasan/tim. Eksekusi cepat lo jadi kunci kesuksesan proyek hari ini.",
            "health": "Fisik lo butuh penyaluran energi positif! Olahraga kardio atau jalan cepat 20 menit bakal bikin mood lo makin glowing.",
        },
        {
            "summary": "Semangat juang lo lagi di puncak! {moon_phase} membuka jalan buat Libra memimpin perubahan di tengah keraguan sekitar.",
            "love": "Lagi gampang bikin orang tertarik karena aura percaya diri lo meluap-luap. Yang single siap-siap dapet notif chat manis!",
            "career": "Fokus tajam bagaikan laser! Jangan biarkan gangguan kecil memecah konsentrasi Libra yang lagi ngejar target.",
            "health": "Jaga kualitas tidur malam ini, matikan notifikasi HP sejam sebelum tidur biar otak Libra dapet recharge sempurna.",
        },
        {
            "summary": "Vibe Libra hari ini tuh pengennya soft life tapi tetep produktif. {moon_phase} memberikan stabilitas batin yang menenangkan.",
            "love": "Cinta tuh butuh kenyamanan nyata, bukan janji manis fobia FOMO. Kalo doi ngajak makan santai, itu udah momen paling sempurna.",
            "career": "Rezeki dan finansial aman stabil. Fokus kerjaan praktis lo dapet apresiasi tinggi karena hasilnya selalu rapi dan konsisten.",
            "health": "Rehat sejenak dari layar HP, mata lo butuh liat yang hijau-hijau. Suasana {weather} pas banget buat jalan santai di alam terbuka.",
        },
        {
            "summary": "Energi kedamaian lagi melingkupi Libra di bawah {moon_phase}. Keputusan praktis lo hari ini sangat tepat dan membawa keberuntungan.",
            "love": "Sikap setia dan perhatian hangat lo bikin pasangan ngerasa aman banget di samping lo. No drama club!",
            "career": "Ketenangan lo di tengah kekacauan kantor jadi penyelamat tim. Tetep stay in your lane dan selesaikan bagian lo dengan sempurna.",
            "health": "Manjakan tubuh dengan makanan bergizi dan wewangian aromaterapi di kamar biar pikiran lo makin segar.",
        },
        {
            "summary": "Estetika dan kenyamanan jiwa jadi prioritas utama Libra. {moon_phase} mendukung lo merawat diri dan menikmati hasil kerja keras.",
            "love": "Lagi memikat dengan kehangatan alaminya. Senyuman tenang lo sukses bikin seseorang kepikiran semalaman.",
            "career": "Prospek bisnis atau keputusan finansial hari ini berjalan sangat menguntungkan. Manfaatkan intuisi praktis lo.",
            "health": "Stretching otot leher dan pundak yang kaku biar energi tubuh Libra kembali mengalir lancar.",
        },
        {
            "summary": "Social battery Libra lagi diisi penuh! Di bawah {moon_phase}, kemampuan komunikasi lo lagi manis banget buat diskusi cerdas.",
            "love": "Flirting banter lo hari ini gampang banget bikin orang salting! Tapi awas ya, jangan tebar pesona berlebihan biar gak bikin salah paham.",
            "career": "Ide-ide out of the box lo bikin teman se-tim kagum. Cuma inget, beresin dulu satu per satu sebelum nambah beban baru.",
            "health": "Overthinking malam hari tuh musuh utama. Pasang playlist lo-fi tenang terus matiin notifikasi biar tidur lo makin nyenyak pas {weather}.",
        },
        {
            "summary": "Pikiran Libra cepat menyerap informasi baru! {moon_phase} membuka jaringan relasi baru yang sangat menguntungkan buat lo.",
            "love": "Obrolan sama gebetan makin nyambung dan berasa punya frekuensi sama. Waktunya buka topik impian masa depan!",
            "career": "Komunikasi profesional lo dapet nilai A+! Presentasi atau diskusi kerjaan berjalan sangat mulus dan menyenangkan.",
            "health": "Jangan lupa minum air putih saat asyik ngobrol atau mengetik. Dehidrasi bisa bikin konsentrasi Libra menurun.",
        },
        {
            "summary": "Daya imajinasi dan fleksibilitas Libra lagi memuncak. Tidak ada masalah yang gak bisa lo selesaikan dengan kelincahan bicara.",
            "love": "Humor cerdas lo jadi magnet utama. Yang single siap-siap kebanjiran balasan story dari kawan lama.",
            "career": "Kemampuan multitasking Libra lagi teruji hebat. Manfaatkan momentum ini buat menyelesaikan tugas administrasi tertunda.",
            "health": "Lakukan olahraga ringan yang menyenangkan seperti jalan santai sambil mendengarkan podcast favorit.",
        },
        {
            "summary": "Fase emosional Libra hari ini tuh melow tapi estetik pas {moon_phase}. Intuisi lo lagi tajem banget buat ngerasain siapa yang tulus.",
            "love": "Tunjukkan rasa bangga dan kasih sayang hangat pada pasangan. Momen romantis manis bakal tercipta malam ini.",
            "career": "Leader vibe lo terpancar jelas. Presentasi atau pitching ide lo bakal diterima hangat, yang penting tetep humble.",
            "health": "Self-care is a must! Bikin seduhan teh hangat pas cuaca {weather} atau dengerin lagu favorit biar emosi lo rilis.",
        },
    ],
    "scorpio": [
        {
            "summary": "Aura Main Character Scorpio hari ini beneran menyala! Di bawah naungan {moon_phase}, energi lo lagi super sat-set eksekusi ide baru tanpa ragu.",
            "love": "Kalo gebetan ngasih sinyal green flag, gercep sapa duluan! Jangan biarin gengsi bikin lo kehilangan momen emas.",
            "career": "Lo lagi slay banget di tempat kerja/kampus! Tugas tumpuk-tumpuk bisa lo babat habis, cuma jaga emosi pas ada revisi dadakan.",
            "health": "Imbangin energi tinggi lo sama minum air putih yang cukup pas cuaca {weather}. Jangan kebanyakan ngopi pas overthinking.",
        },
        {
            "summary": "Lagi penuh energi positif! Percikan kosmik {moon_phase} menajamkan intuisi Scorpio buat mengambil peluang emas yang dilewati orang lain.",
            "love": "Cinta tuh butuh aksi nyata, bukan sekadar kode. Kejujuran lo justru bikin doi makin salting hari ini.",
            "career": "Ide berani lo dapet sorotan positif dari atasan/tim. Eksekusi cepat lo jadi kunci kesuksesan proyek hari ini.",
            "health": "Fisik lo butuh penyaluran energi positif! Olahraga kardio atau jalan cepat 20 menit bakal bikin mood lo makin glowing.",
        },
        {
            "summary": "Semangat juang lo lagi di puncak! {moon_phase} membuka jalan buat Scorpio memimpin perubahan di tengah keraguan sekitar.",
            "love": "Lagi gampang bikin orang tertarik karena aura percaya diri lo meluap-luap. Yang single siap-siap dapet notif chat manis!",
            "career": "Fokus tajam bagaikan laser! Jangan biarkan gangguan kecil memecah konsentrasi Scorpio yang lagi ngejar target.",
            "health": "Jaga kualitas tidur malam ini, matikan notifikasi HP sejam sebelum tidur biar otak Scorpio dapet recharge sempurna.",
        },
        {
            "summary": "Vibe Scorpio hari ini tuh pengennya soft life tapi tetep produktif. {moon_phase} memberikan stabilitas batin yang menenangkan.",
            "love": "Cinta tuh butuh kenyamanan nyata, bukan janji manis fobia FOMO. Kalo doi ngajak makan santai, itu udah momen paling sempurna.",
            "career": "Rezeki dan finansial aman stabil. Fokus kerjaan praktis lo dapet apresiasi tinggi karena hasilnya selalu rapi dan konsisten.",
            "health": "Rehat sejenak dari layar HP, mata lo butuh liat yang hijau-hijau. Suasana {weather} pas banget buat jalan santai di alam terbuka.",
        },
        {
            "summary": "Energi kedamaian lagi melingkupi Scorpio di bawah {moon_phase}. Keputusan praktis lo hari ini sangat tepat dan membawa keberuntungan.",
            "love": "Sikap setia dan perhatian hangat lo bikin pasangan ngerasa aman banget di samping lo. No drama club!",
            "career": "Ketenangan lo di tengah kekacauan kantor jadi penyelamat tim. Tetep stay in your lane dan selesaikan bagian lo dengan sempurna.",
            "health": "Manjakan tubuh dengan makanan bergizi dan wewangian aromaterapi di kamar biar pikiran lo makin segar.",
        },
        {
            "summary": "Estetika dan kenyamanan jiwa jadi prioritas utama Scorpio. {moon_phase} mendukung lo merawat diri dan menikmati hasil kerja keras.",
            "love": "Lagi memikat dengan kehangatan alaminya. Senyuman tenang lo sukses bikin seseorang kepikiran semalaman.",
            "career": "Prospek bisnis atau keputusan finansial hari ini berjalan sangat menguntungkan. Manfaatkan intuisi praktis lo.",
            "health": "Stretching otot leher dan pundak yang kaku biar energi tubuh Scorpio kembali mengalir lancar.",
        },
        {
            "summary": "Social battery Scorpio lagi diisi penuh! Di bawah {moon_phase}, kemampuan komunikasi lo lagi manis banget buat diskusi cerdas.",
            "love": "Flirting banter lo hari ini gampang banget bikin orang salting! Tapi awas ya, jangan tebar pesona berlebihan biar gak bikin salah paham.",
            "career": "Ide-ide out of the box lo bikin teman se-tim kagum. Cuma inget, beresin dulu satu per satu sebelum nambah beban baru.",
            "health": "Overthinking malam hari tuh musuh utama. Pasang playlist lo-fi tenang terus matiin notifikasi biar tidur lo makin nyenyak pas {weather}.",
        },
        {
            "summary": "Pikiran Scorpio cepat menyerap informasi baru! {moon_phase} membuka jaringan relasi baru yang sangat menguntungkan buat lo.",
            "love": "Obrolan sama gebetan makin nyambung dan berasa punya frekuensi sama. Waktunya buka topik impian masa depan!",
            "career": "Komunikasi profesional lo dapet nilai A+! Presentasi atau diskusi kerjaan berjalan sangat mulus dan menyenangkan.",
            "health": "Jangan lupa minum air putih saat asyik ngobrol atau mengetik. Dehidrasi bisa bikin konsentrasi Scorpio menurun.",
        },
        {
            "summary": "Daya imajinasi dan fleksibilitas Scorpio lagi memuncak. Tidak ada masalah yang gak bisa lo selesaikan dengan kelincahan bicara.",
            "love": "Humor cerdas lo jadi magnet utama. Yang single siap-siap kebanjiran balasan story dari kawan lama.",
            "career": "Kemampuan multitasking Scorpio lagi teruji hebat. Manfaatkan momentum ini buat menyelesaikan tugas administrasi tertunda.",
            "health": "Lakukan olahraga ringan yang menyenangkan seperti jalan santai sambil mendengarkan podcast favorit.",
        },
        {
            "summary": "Fase emosional Scorpio hari ini tuh melow tapi estetik pas {moon_phase}. Intuisi lo lagi tajem banget buat ngerasain siapa yang tulus.",
            "love": "Tunjukkan rasa bangga dan kasih sayang hangat pada pasangan. Momen romantis manis bakal tercipta malam ini.",
            "career": "Leader vibe lo terpancar jelas. Presentasi atau pitching ide lo bakal diterima hangat, yang penting tetep humble.",
            "health": "Self-care is a must! Bikin seduhan teh hangat pas cuaca {weather} atau dengerin lagu favorit biar emosi lo rilis.",
        },
    ],
    "sagittarius": [
        {
            "summary": "Aura Main Character Sagittarius hari ini beneran menyala! Di bawah naungan {moon_phase}, energi lo lagi super sat-set eksekusi ide baru tanpa ragu.",
            "love": "Kalo gebetan ngasih sinyal green flag, gercep sapa duluan! Jangan biarin gengsi bikin lo kehilangan momen emas.",
            "career": "Lo lagi slay banget di tempat kerja/kampus! Tugas tumpuk-tumpuk bisa lo babat habis, cuma jaga emosi pas ada revisi dadakan.",
            "health": "Imbangin energi tinggi lo sama minum air putih yang cukup pas cuaca {weather}. Jangan kebanyakan ngopi pas overthinking.",
        },
        {
            "summary": "Lagi penuh energi positif! Percikan kosmik {moon_phase} menajamkan intuisi Sagittarius buat mengambil peluang emas yang dilewati orang lain.",
            "love": "Cinta tuh butuh aksi nyata, bukan sekadar kode. Kejujuran lo justru bikin doi makin salting hari ini.",
            "career": "Ide berani lo dapet sorotan positif dari atasan/tim. Eksekusi cepat lo jadi kunci kesuksesan proyek hari ini.",
            "health": "Fisik lo butuh penyaluran energi positif! Olahraga kardio atau jalan cepat 20 menit bakal bikin mood lo makin glowing.",
        },
        {
            "summary": "Semangat juang lo lagi di puncak! {moon_phase} membuka jalan buat Sagittarius memimpin perubahan di tengah keraguan sekitar.",
            "love": "Lagi gampang bikin orang tertarik karena aura percaya diri lo meluap-luap. Yang single siap-siap dapet notif chat manis!",
            "career": "Fokus tajam bagaikan laser! Jangan biarkan gangguan kecil memecah konsentrasi Sagittarius yang lagi ngejar target.",
            "health": "Jaga kualitas tidur malam ini, matikan notifikasi HP sejam sebelum tidur biar otak Sagittarius dapet recharge sempurna.",
        },
        {
            "summary": "Vibe Sagittarius hari ini tuh pengennya soft life tapi tetep produktif. {moon_phase} memberikan stabilitas batin yang menenangkan.",
            "love": "Cinta tuh butuh kenyamanan nyata, bukan janji manis fobia FOMO. Kalo doi ngajak makan santai, itu udah momen paling sempurna.",
            "career": "Rezeki dan finansial aman stabil. Fokus kerjaan praktis lo dapet apresiasi tinggi karena hasilnya selalu rapi dan konsisten.",
            "health": "Rehat sejenak dari layar HP, mata lo butuh liat yang hijau-hijau. Suasana {weather} pas banget buat jalan santai di alam terbuka.",
        },
        {
            "summary": "Energi kedamaian lagi melingkupi Sagittarius di bawah {moon_phase}. Keputusan praktis lo hari ini sangat tepat dan membawa keberuntungan.",
            "love": "Sikap setia dan perhatian hangat lo bikin pasangan ngerasa aman banget di samping lo. No drama club!",
            "career": "Ketenangan lo di tengah kekacauan kantor jadi penyelamat tim. Tetep stay in your lane dan selesaikan bagian lo dengan sempurna.",
            "health": "Manjakan tubuh dengan makanan bergizi dan wewangian aromaterapi di kamar biar pikiran lo makin segar.",
        },
        {
            "summary": "Estetika dan kenyamanan jiwa jadi prioritas utama Sagittarius. {moon_phase} mendukung lo merawat diri dan menikmati hasil kerja keras.",
            "love": "Lagi memikat dengan kehangatan alaminya. Senyuman tenang lo sukses bikin seseorang kepikiran semalaman.",
            "career": "Prospek bisnis atau keputusan finansial hari ini berjalan sangat menguntungkan. Manfaatkan intuisi praktis lo.",
            "health": "Stretching otot leher dan pundak yang kaku biar energi tubuh Sagittarius kembali mengalir lancar.",
        },
        {
            "summary": "Social battery Sagittarius lagi diisi penuh! Di bawah {moon_phase}, kemampuan komunikasi lo lagi manis banget buat diskusi cerdas.",
            "love": "Flirting banter lo hari ini gampang banget bikin orang salting! Tapi awas ya, jangan tebar pesona berlebihan biar gak bikin salah paham.",
            "career": "Ide-ide out of the box lo bikin teman se-tim kagum. Cuma inget, beresin dulu satu per satu sebelum nambah beban baru.",
            "health": "Overthinking malam hari tuh musuh utama. Pasang playlist lo-fi tenang terus matiin notifikasi biar tidur lo makin nyenyak pas {weather}.",
        },
        {
            "summary": "Pikiran Sagittarius cepat menyerap informasi baru! {moon_phase} membuka jaringan relasi baru yang sangat menguntungkan buat lo.",
            "love": "Obrolan sama gebetan makin nyambung dan berasa punya frekuensi sama. Waktunya buka topik impian masa depan!",
            "career": "Komunikasi profesional lo dapet nilai A+! Presentasi atau diskusi kerjaan berjalan sangat mulus dan menyenangkan.",
            "health": "Jangan lupa minum air putih saat asyik ngobrol atau mengetik. Dehidrasi bisa bikin konsentrasi Sagittarius menurun.",
        },
        {
            "summary": "Daya imajinasi dan fleksibilitas Sagittarius lagi memuncak. Tidak ada masalah yang gak bisa lo selesaikan dengan kelincahan bicara.",
            "love": "Humor cerdas lo jadi magnet utama. Yang single siap-siap kebanjiran balasan story dari kawan lama.",
            "career": "Kemampuan multitasking Sagittarius lagi teruji hebat. Manfaatkan momentum ini buat menyelesaikan tugas administrasi tertunda.",
            "health": "Lakukan olahraga ringan yang menyenangkan seperti jalan santai sambil mendengarkan podcast favorit.",
        },
        {
            "summary": "Fase emosional Sagittarius hari ini tuh melow tapi estetik pas {moon_phase}. Intuisi lo lagi tajem banget buat ngerasain siapa yang tulus.",
            "love": "Tunjukkan rasa bangga dan kasih sayang hangat pada pasangan. Momen romantis manis bakal tercipta malam ini.",
            "career": "Leader vibe lo terpancar jelas. Presentasi atau pitching ide lo bakal diterima hangat, yang penting tetep humble.",
            "health": "Self-care is a must! Bikin seduhan teh hangat pas cuaca {weather} atau dengerin lagu favorit biar emosi lo rilis.",
        },
    ],
    "capricorn": [
        {
            "summary": "Aura Main Character Capricorn hari ini beneran menyala! Di bawah naungan {moon_phase}, energi lo lagi super sat-set eksekusi ide baru tanpa ragu.",
            "love": "Kalo gebetan ngasih sinyal green flag, gercep sapa duluan! Jangan biarin gengsi bikin lo kehilangan momen emas.",
            "career": "Lo lagi slay banget di tempat kerja/kampus! Tugas tumpuk-tumpuk bisa lo babat habis, cuma jaga emosi pas ada revisi dadakan.",
            "health": "Imbangin energi tinggi lo sama minum air putih yang cukup pas cuaca {weather}. Jangan kebanyakan ngopi pas overthinking.",
        },
        {
            "summary": "Lagi penuh energi positif! Percikan kosmik {moon_phase} menajamkan intuisi Capricorn buat mengambil peluang emas yang dilewati orang lain.",
            "love": "Cinta tuh butuh aksi nyata, bukan sekadar kode. Kejujuran lo justru bikin doi makin salting hari ini.",
            "career": "Ide berani lo dapet sorotan positif dari atasan/tim. Eksekusi cepat lo jadi kunci kesuksesan proyek hari ini.",
            "health": "Fisik lo butuh penyaluran energi positif! Olahraga kardio atau jalan cepat 20 menit bakal bikin mood lo makin glowing.",
        },
        {
            "summary": "Semangat juang lo lagi di puncak! {moon_phase} membuka jalan buat Capricorn memimpin perubahan di tengah keraguan sekitar.",
            "love": "Lagi gampang bikin orang tertarik karena aura percaya diri lo meluap-luap. Yang single siap-siap dapet notif chat manis!",
            "career": "Fokus tajam bagaikan laser! Jangan biarkan gangguan kecil memecah konsentrasi Capricorn yang lagi ngejar target.",
            "health": "Jaga kualitas tidur malam ini, matikan notifikasi HP sejam sebelum tidur biar otak Capricorn dapet recharge sempurna.",
        },
        {
            "summary": "Vibe Capricorn hari ini tuh pengennya soft life tapi tetep produktif. {moon_phase} memberikan stabilitas batin yang menenangkan.",
            "love": "Cinta tuh butuh kenyamanan nyata, bukan janji manis fobia FOMO. Kalo doi ngajak makan santai, itu udah momen paling sempurna.",
            "career": "Rezeki dan finansial aman stabil. Fokus kerjaan praktis lo dapet apresiasi tinggi karena hasilnya selalu rapi dan konsisten.",
            "health": "Rehat sejenak dari layar HP, mata lo butuh liat yang hijau-hijau. Suasana {weather} pas banget buat jalan santai di alam terbuka.",
        },
        {
            "summary": "Energi kedamaian lagi melingkupi Capricorn di bawah {moon_phase}. Keputusan praktis lo hari ini sangat tepat dan membawa keberuntungan.",
            "love": "Sikap setia dan perhatian hangat lo bikin pasangan ngerasa aman banget di samping lo. No drama club!",
            "career": "Ketenangan lo di tengah kekacauan kantor jadi penyelamat tim. Tetep stay in your lane dan selesaikan bagian lo dengan sempurna.",
            "health": "Manjakan tubuh dengan makanan bergizi dan wewangian aromaterapi di kamar biar pikiran lo makin segar.",
        },
        {
            "summary": "Estetika dan kenyamanan jiwa jadi prioritas utama Capricorn. {moon_phase} mendukung lo merawat diri dan menikmati hasil kerja keras.",
            "love": "Lagi memikat dengan kehangatan alaminya. Senyuman tenang lo sukses bikin seseorang kepikiran semalaman.",
            "career": "Prospek bisnis atau keputusan finansial hari ini berjalan sangat menguntungkan. Manfaatkan intuisi praktis lo.",
            "health": "Stretching otot leher dan pundak yang kaku biar energi tubuh Capricorn kembali mengalir lancar.",
        },
        {
            "summary": "Social battery Capricorn lagi diisi penuh! Di bawah {moon_phase}, kemampuan komunikasi lo lagi manis banget buat diskusi cerdas.",
            "love": "Flirting banter lo hari ini gampang banget bikin orang salting! Tapi awas ya, jangan tebar pesona berlebihan biar gak bikin salah paham.",
            "career": "Ide-ide out of the box lo bikin teman se-tim kagum. Cuma inget, beresin dulu satu per satu sebelum nambah beban baru.",
            "health": "Overthinking malam hari tuh musuh utama. Pasang playlist lo-fi tenang terus matiin notifikasi biar tidur lo makin nyenyak pas {weather}.",
        },
        {
            "summary": "Pikiran Capricorn cepat menyerap informasi baru! {moon_phase} membuka jaringan relasi baru yang sangat menguntungkan buat lo.",
            "love": "Obrolan sama gebetan makin nyambung dan berasa punya frekuensi sama. Waktunya buka topik impian masa depan!",
            "career": "Komunikasi profesional lo dapet nilai A+! Presentasi atau diskusi kerjaan berjalan sangat mulus dan menyenangkan.",
            "health": "Jangan lupa minum air putih saat asyik ngobrol atau mengetik. Dehidrasi bisa bikin konsentrasi Capricorn menurun.",
        },
        {
            "summary": "Daya imajinasi dan fleksibilitas Capricorn lagi memuncak. Tidak ada masalah yang gak bisa lo selesaikan dengan kelincahan bicara.",
            "love": "Humor cerdas lo jadi magnet utama. Yang single siap-siap kebanjiran balasan story dari kawan lama.",
            "career": "Kemampuan multitasking Capricorn lagi teruji hebat. Manfaatkan momentum ini buat menyelesaikan tugas administrasi tertunda.",
            "health": "Lakukan olahraga ringan yang menyenangkan seperti jalan santai sambil mendengarkan podcast favorit.",
        },
        {
            "summary": "Fase emosional Capricorn hari ini tuh melow tapi estetik pas {moon_phase}. Intuisi lo lagi tajem banget buat ngerasain siapa yang tulus.",
            "love": "Tunjukkan rasa bangga dan kasih sayang hangat pada pasangan. Momen romantis manis bakal tercipta malam ini.",
            "career": "Leader vibe lo terpancar jelas. Presentasi atau pitching ide lo bakal diterima hangat, yang penting tetep humble.",
            "health": "Self-care is a must! Bikin seduhan teh hangat pas cuaca {weather} atau dengerin lagu favorit biar emosi lo rilis.",
        },
    ],
    "aquarius": [
        {
            "summary": "Aura Main Character Aquarius hari ini beneran menyala! Di bawah naungan {moon_phase}, energi lo lagi super sat-set eksekusi ide baru tanpa ragu.",
            "love": "Kalo gebetan ngasih sinyal green flag, gercep sapa duluan! Jangan biarin gengsi bikin lo kehilangan momen emas.",
            "career": "Lo lagi slay banget di tempat kerja/kampus! Tugas tumpuk-tumpuk bisa lo babat habis, cuma jaga emosi pas ada revisi dadakan.",
            "health": "Imbangin energi tinggi lo sama minum air putih yang cukup pas cuaca {weather}. Jangan kebanyakan ngopi pas overthinking.",
        },
        {
            "summary": "Lagi penuh energi positif! Percikan kosmik {moon_phase} menajamkan intuisi Aquarius buat mengambil peluang emas yang dilewati orang lain.",
            "love": "Cinta tuh butuh aksi nyata, bukan sekadar kode. Kejujuran lo justru bikin doi makin salting hari ini.",
            "career": "Ide berani lo dapet sorotan positif dari atasan/tim. Eksekusi cepat lo jadi kunci kesuksesan proyek hari ini.",
            "health": "Fisik lo butuh penyaluran energi positif! Olahraga kardio atau jalan cepat 20 menit bakal bikin mood lo makin glowing.",
        },
        {
            "summary": "Semangat juang lo lagi di puncak! {moon_phase} membuka jalan buat Aquarius memimpin perubahan di tengah keraguan sekitar.",
            "love": "Lagi gampang bikin orang tertarik karena aura percaya diri lo meluap-luap. Yang single siap-siap dapet notif chat manis!",
            "career": "Fokus tajam bagaikan laser! Jangan biarkan gangguan kecil memecah konsentrasi Aquarius yang lagi ngejar target.",
            "health": "Jaga kualitas tidur malam ini, matikan notifikasi HP sejam sebelum tidur biar otak Aquarius dapet recharge sempurna.",
        },
        {
            "summary": "Vibe Aquarius hari ini tuh pengennya soft life tapi tetep produktif. {moon_phase} memberikan stabilitas batin yang menenangkan.",
            "love": "Cinta tuh butuh kenyamanan nyata, bukan janji manis fobia FOMO. Kalo doi ngajak makan santai, itu udah momen paling sempurna.",
            "career": "Rezeki dan finansial aman stabil. Fokus kerjaan praktis lo dapet apresiasi tinggi karena hasilnya selalu rapi dan konsisten.",
            "health": "Rehat sejenak dari layar HP, mata lo butuh liat yang hijau-hijau. Suasana {weather} pas banget buat jalan santai di alam terbuka.",
        },
        {
            "summary": "Energi kedamaian lagi melingkupi Aquarius di bawah {moon_phase}. Keputusan praktis lo hari ini sangat tepat dan membawa keberuntungan.",
            "love": "Sikap setia dan perhatian hangat lo bikin pasangan ngerasa aman banget di samping lo. No drama club!",
            "career": "Ketenangan lo di tengah kekacauan kantor jadi penyelamat tim. Tetep stay in your lane dan selesaikan bagian lo dengan sempurna.",
            "health": "Manjakan tubuh dengan makanan bergizi dan wewangian aromaterapi di kamar biar pikiran lo makin segar.",
        },
        {
            "summary": "Estetika dan kenyamanan jiwa jadi prioritas utama Aquarius. {moon_phase} mendukung lo merawat diri dan menikmati hasil kerja keras.",
            "love": "Lagi memikat dengan kehangatan alaminya. Senyuman tenang lo sukses bikin seseorang kepikiran semalaman.",
            "career": "Prospek bisnis atau keputusan finansial hari ini berjalan sangat menguntungkan. Manfaatkan intuisi praktis lo.",
            "health": "Stretching otot leher dan pundak yang kaku biar energi tubuh Aquarius kembali mengalir lancar.",
        },
        {
            "summary": "Social battery Aquarius lagi diisi penuh! Di bawah {moon_phase}, kemampuan komunikasi lo lagi manis banget buat diskusi cerdas.",
            "love": "Flirting banter lo hari ini gampang banget bikin orang salting! Tapi awas ya, jangan tebar pesona berlebihan biar gak bikin salah paham.",
            "career": "Ide-ide out of the box lo bikin teman se-tim kagum. Cuma inget, beresin dulu satu per satu sebelum nambah beban baru.",
            "health": "Overthinking malam hari tuh musuh utama. Pasang playlist lo-fi tenang terus matiin notifikasi biar tidur lo makin nyenyak pas {weather}.",
        },
        {
            "summary": "Pikiran Aquarius cepat menyerap informasi baru! {moon_phase} membuka jaringan relasi baru yang sangat menguntungkan buat lo.",
            "love": "Obrolan sama gebetan makin nyambung dan berasa punya frekuensi sama. Waktunya buka topik impian masa depan!",
            "career": "Komunikasi profesional lo dapet nilai A+! Presentasi atau diskusi kerjaan berjalan sangat mulus dan menyenangkan.",
            "health": "Jangan lupa minum air putih saat asyik ngobrol atau mengetik. Dehidrasi bisa bikin konsentrasi Aquarius menurun.",
        },
        {
            "summary": "Daya imajinasi dan fleksibilitas Aquarius lagi memuncak. Tidak ada masalah yang gak bisa lo selesaikan dengan kelincahan bicara.",
            "love": "Humor cerdas lo jadi magnet utama. Yang single siap-siap kebanjiran balasan story dari kawan lama.",
            "career": "Kemampuan multitasking Aquarius lagi teruji hebat. Manfaatkan momentum ini buat menyelesaikan tugas administrasi tertunda.",
            "health": "Lakukan olahraga ringan yang menyenangkan seperti jalan santai sambil mendengarkan podcast favorit.",
        },
        {
            "summary": "Fase emosional Aquarius hari ini tuh melow tapi estetik pas {moon_phase}. Intuisi lo lagi tajem banget buat ngerasain siapa yang tulus.",
            "love": "Tunjukkan rasa bangga dan kasih sayang hangat pada pasangan. Momen romantis manis bakal tercipta malam ini.",
            "career": "Leader vibe lo terpancar jelas. Presentasi atau pitching ide lo bakal diterima hangat, yang penting tetep humble.",
            "health": "Self-care is a must! Bikin seduhan teh hangat pas cuaca {weather} atau dengerin lagu favorit biar emosi lo rilis.",
        },
    ],
    "pisces": [
        {
            "summary": "Aura Main Character Pisces hari ini beneran menyala! Di bawah naungan {moon_phase}, energi lo lagi super sat-set eksekusi ide baru tanpa ragu.",
            "love": "Kalo gebetan ngasih sinyal green flag, gercep sapa duluan! Jangan biarin gengsi bikin lo kehilangan momen emas.",
            "career": "Lo lagi slay banget di tempat kerja/kampus! Tugas tumpuk-tumpuk bisa lo babat habis, cuma jaga emosi pas ada revisi dadakan.",
            "health": "Imbangin energi tinggi lo sama minum air putih yang cukup pas cuaca {weather}. Jangan kebanyakan ngopi pas overthinking.",
        },
        {
            "summary": "Lagi penuh energi positif! Percikan kosmik {moon_phase} menajamkan intuisi Pisces buat mengambil peluang emas yang dilewati orang lain.",
            "love": "Cinta tuh butuh aksi nyata, bukan sekadar kode. Kejujuran lo justru bikin doi makin salting hari ini.",
            "career": "Ide berani lo dapet sorotan positif dari atasan/tim. Eksekusi cepat lo jadi kunci kesuksesan proyek hari ini.",
            "health": "Fisik lo butuh penyaluran energi positif! Olahraga kardio atau jalan cepat 20 menit bakal bikin mood lo makin glowing.",
        },
        {
            "summary": "Semangat juang lo lagi di puncak! {moon_phase} membuka jalan buat Pisces memimpin perubahan di tengah keraguan sekitar.",
            "love": "Lagi gampang bikin orang tertarik karena aura percaya diri lo meluap-luap. Yang single siap-siap dapet notif chat manis!",
            "career": "Fokus tajam bagaikan laser! Jangan biarkan gangguan kecil memecah konsentrasi Pisces yang lagi ngejar target.",
            "health": "Jaga kualitas tidur malam ini, matikan notifikasi HP sejam sebelum tidur biar otak Pisces dapet recharge sempurna.",
        },
        {
            "summary": "Vibe Pisces hari ini tuh pengennya soft life tapi tetep produktif. {moon_phase} memberikan stabilitas batin yang menenangkan.",
            "love": "Cinta tuh butuh kenyamanan nyata, bukan janji manis fobia FOMO. Kalo doi ngajak makan santai, itu udah momen paling sempurna.",
            "career": "Rezeki dan finansial aman stabil. Fokus kerjaan praktis lo dapet apresiasi tinggi karena hasilnya selalu rapi dan konsisten.",
            "health": "Rehat sejenak dari layar HP, mata lo butuh liat yang hijau-hijau. Suasana {weather} pas banget buat jalan santai di alam terbuka.",
        },
        {
            "summary": "Energi kedamaian lagi melingkupi Pisces di bawah {moon_phase}. Keputusan praktis lo hari ini sangat tepat dan membawa keberuntungan.",
            "love": "Sikap setia dan perhatian hangat lo bikin pasangan ngerasa aman banget di samping lo. No drama club!",
            "career": "Ketenangan lo di tengah kekacauan kantor jadi penyelamat tim. Tetep stay in your lane dan selesaikan bagian lo dengan sempurna.",
            "health": "Manjakan tubuh dengan makanan bergizi dan wewangian aromaterapi di kamar biar pikiran lo makin segar.",
        },
        {
            "summary": "Estetika dan kenyamanan jiwa jadi prioritas utama Pisces. {moon_phase} mendukung lo merawat diri dan menikmati hasil kerja keras.",
            "love": "Lagi memikat dengan kehangatan alaminya. Senyuman tenang lo sukses bikin seseorang kepikiran semalaman.",
            "career": "Prospek bisnis atau keputusan finansial hari ini berjalan sangat menguntungkan. Manfaatkan intuisi praktis lo.",
            "health": "Stretching otot leher dan pundak yang kaku biar energi tubuh Pisces kembali mengalir lancar.",
        },
        {
            "summary": "Social battery Pisces lagi diisi penuh! Di bawah {moon_phase}, kemampuan komunikasi lo lagi manis banget buat diskusi cerdas.",
            "love": "Flirting banter lo hari ini gampang banget bikin orang salting! Tapi awas ya, jangan tebar pesona berlebihan biar gak bikin salah paham.",
            "career": "Ide-ide out of the box lo bikin teman se-tim kagum. Cuma inget, beresin dulu satu per satu sebelum nambah beban baru.",
            "health": "Overthinking malam hari tuh musuh utama. Pasang playlist lo-fi tenang terus matiin notifikasi biar tidur lo makin nyenyak pas {weather}.",
        },
        {
            "summary": "Pikiran Pisces cepat menyerap informasi baru! {moon_phase} membuka jaringan relasi baru yang sangat menguntungkan buat lo.",
            "love": "Obrolan sama gebetan makin nyambung dan berasa punya frekuensi sama. Waktunya buka topik impian masa depan!",
            "career": "Komunikasi profesional lo dapet nilai A+! Presentasi atau diskusi kerjaan berjalan sangat mulus dan menyenangkan.",
            "health": "Jangan lupa minum air putih saat asyik ngobrol atau mengetik. Dehidrasi bisa bikin konsentrasi Pisces menurun.",
        },
        {
            "summary": "Daya imajinasi dan fleksibilitas Pisces lagi memuncak. Tidak ada masalah yang gak bisa lo selesaikan dengan kelincahan bicara.",
            "love": "Humor cerdas lo jadi magnet utama. Yang single siap-siap kebanjiran balasan story dari kawan lama.",
            "career": "Kemampuan multitasking Pisces lagi teruji hebat. Manfaatkan momentum ini buat menyelesaikan tugas administrasi tertunda.",
            "health": "Lakukan olahraga ringan yang menyenangkan seperti jalan santai sambil mendengarkan podcast favorit.",
        },
        {
            "summary": "Fase emosional Pisces hari ini tuh melow tapi estetik pas {moon_phase}. Intuisi lo lagi tajem banget buat ngerasain siapa yang tulus.",
            "love": "Tunjukkan rasa bangga dan kasih sayang hangat pada pasangan. Momen romantis manis bakal tercipta malam ini.",
            "career": "Leader vibe lo terpancar jelas. Presentasi atau pitching ide lo bakal diterima hangat, yang penting tetep humble.",
            "health": "Self-care is a must! Bikin seduhan teh hangat pas cuaca {weather} atau dengerin lagu favorit biar emosi lo rilis.",
        },
    ],
}
MUSIC_BANK = {
    "aries": [
        ("Unstoppable", "Sia", "🔥 Pop Rock Energetik", "Lagu bernuansa membara ini membakar semangat juang dan dorongan eksekusi Aries hari ini."),
        ("Believer", "Imagine Dragons", "⚡ Alternative Rock", "Menemani aura Main Character Aries yang pantang menyerah dan berani beda."),
        ("Don't Stop Me Now", "Queen", "🎸 Classic Rock Energy", "Energi positif membara yang bikin mood Aries meledak-ledak penuh semangat sepanjang hari."),
        ("Faded", "Alan Walker", "🎧 Electro Dance", "Dentuman beat lincah yang membakar semangat eksekusi proyek Aries."),
        ("Stronger", "Kanye West", "🏋️ Hip Hop Hustle", "Bahan bakar kepercayaan diri Aries untuk melibas godaan rasa malas."),
        ("Titanium", "David Guetta ft. Sia", "✨ EDM Banger", "Menggambarkan jiwa Aries yang tegar dan tidak gampang dijatuhkan gosip miring."),
        ("Eye of the Tiger", "Survivor", "🏆 Action Anthem", "Lagu wajib buat Aries yang lagi pengen fokus mencapai target utama harian."),
        ("Run the World (Girls)", "Beyoncé", "👑 Slay Pop", "Menguatkan aura karismatik dan kepemimpinan alami Aries sebagai pelopor."),
        ("Lose Yourself", "Eminem", "🎯 Hip Hop Focus", "Pendukung ritme kerja Aries untuk mempertahankan fokus tinggi tanpa kompromi."),
        ("Hall of Fame", "The Script", "🏆 Inspirational Rock", "Pengingat bahwa dedikasi dan keberanian Aries bakal membuahkan hasil membanggakan."),
        ("Centuries", "Fall Out Boy", "🔥 Power Rock", "Pengobar semangat keberanian Aries untuk membuat gebrakan hebat."),
        ("High Hopes", "Panic! At The Disco", "🚀 Ambition Pop", "Standar tinggi yang memicu ambisi besar Aries mencapai kesuksesan."),
        ("Counting Stars", "OneRepublic", "🗺️ Upbeat Folk Pop", "Optimisme tinggi yang mengiringi langkah cepat Aries hari ini."),
        ("The Pretender", "Foo Fighters", "🎸 Hard Rock Focus", "Dentuman drum cepat yang selaras dengan kecepatan gerak Aries."),
        ("American Idiot", "Green Day", "⚡ Punk Rock Energy", "Energi spontan yang melepaskan rasa penat dan stres Aries."),
    ],
    "taurus": [
        ("golden hour", "JVKE", "🎹 Cinematic Piano Pop", "Alunan nada hangat yang menenangkan batin dan memanjakan kenyamanan santai Taurus."),
        ("That's What I Like", "Bruno Mars", "🍩 Smooth RnB & Funk", "Cocok banget buat Taurus yang lagi pengen dimanja makanan enak dan vibes mewah."),
        ("Every Summertime", "NIKI", "🍯 Retro Chill Pop", "Alunan lagu santai yang bikin hari Taurus berasa manis dan bebas stres."),
        ("Just The Way You Are", "Bruno Mars", "💖 Romantic Pop", "Pemberi rasa aman dan kehangatan romantis yang pas buat hati Taurus."),
        ("I Like Me Better", "Lauv", "🌿 Indie Chill", "Melengkapi kebahagiaan simpel Taurus saat menikmati momen ngopi di sore hari."),
        ("Peaches", "Justin Bieber", "🍑 Smooth RnB Groove", "Irama santai yang bikin Taurus betah leyeh-leyeh di tempat paling cozy."),
        ("Sunflower", "Post Malone & Swae Lee", "🌻 Chill Vibe", "Vibe hangat yang bikin perasaan Taurus rileks tanpa drama."),
        ("Coffee", "beabadoobee", "☕ Acoustic Bedroom Pop", "Alunan gitar akustik lembut yang menemani kenyamanan kamar Taurus."),
        ("Best Part", "Daniel Caesar", "🍯 Sweet Soul RnB", "Keharmonisan rasa manis yang sangat disukai jiwa lembut Taurus."),
        ("Pink + White", "Frank Ocean", "🌊 Atmospheric RnB", "Suasana musik hangat yang pas untuk merilekskan otot-otot tegang Taurus."),
        ("Texas Sun", "Leon Bridges", "🌾 Warm Vintage Soul", "Nuansa sore hangat yang memberikan kedamaian mendalam bagi Taurus."),
        ("Butterflies", "Kacey Musgraves", "🦋 Country Pop Chill", "Keindahan melodi manis yang menenangkan suasana hati Taurus."),
        ("Best Friend", "Rex Orange County", "🎷 Chill Indie Pop", "Kesetiaan hangat yang melengkapi momen berkumpul santai Taurus."),
        ("Snooze", "SZA", "🍯 Sweet RnB", "Irama santai yang memberikan kenyamanan emosional bagi Taurus."),
        ("Thinking Out Loud", "Ed Sheeran", "🎸 Blue-Eyed Soul", "Kehangatan cinta tulus yang memanjakan perasaan hangat Taurus."),
    ],
    "gemini": [
        ("As It Was", "Harry Styles", "✨ Synth-Pop Upbeat", "Melodi ceria yang menyalakan daya imajinasi, kelincahan komunikasi, dan kecerdasan Gemini."),
        ("Levitating", "Dua Lipa", "🪩 Nu-Disco Dance", "Meningkatkan social battery Gemini buat ngobrol dan tebar pesona positif."),
        ("Espresso", "Sabrina Carpenter", "☕ Funky Summer Pop", "Lagu flirty & witty yang pas banget sama gaya Gemini yang humoris cerdas."),
        ("Something Just Like This", "The Chainsmokers & Coldplay", "🌌 Electro Pop", "Menyalakan daya imajinasi Gemini buat bikin ide-ide unik out of the box."),
        ("Attention", "Charlie Puth", "🕺 Groove RnB", "Irama bass yang bikin Gemini makin pede dan menarik perhatian kawan ngobrol."),
        ("High School in Jakarta", "NIKI", "🎓 Nostalgic Pop", "Membawa keceriaan cerita konyol dan nostalgia manis bagi Gemini."),
        ("Butter", "BTS", "🧈 Funky Dance Pop", "Lagu ceria yang bikin hari Gemini terasa mulus dan penuh senyuman."),
        ("Blinding Lights", "The Weeknd", "🤖 80s Synthwave", "Vibe retro futuristik yang cocok dengan cara berpikir cepat Gemini."),
        ("Get Lucky", "Daft Punk", "🧪 Disco Funk Fusion", "Perpaduan ritme ceria yang membebaskan kreativitas serba bisa Gemini."),
        ("Heat Waves", "Glass Animals", "🚀 Psychedelic Pop Synth", "Alunan santai yang menemani eksplorasi ide-ide baru Gemini."),
        ("Say So", "Doja Cat", "🪩 Retro Disco Pop", "Keceriaan irama disco yang memancar indah dalam obrolan Gemini."),
        ("Uptown Funk", "Mark Ronson ft. Bruno Mars", "🎷 Funky Dance Groove", "Bahan bakar energi humoris yang memeriahkan suasana hari Gemini."),
        ("Summer", "Calvin Harris", "☀️ Summer Dance Anthem", "Perpaduan nada ceria yang meningkatkan keceriaan sosial Gemini."),
        ("Youth", "Troye Sivan", "✨ Electro Pop", "Keceriaan jiwa muda Gemini yang tak pernah kehabisan ide kreatif."),
        ("Light Switch", "Charlie Puth", "💡 Funky Pop", "Detakan ritme cerius yang pas dengan kecepatan gerak imajinasi Gemini."),
    ],
    "cancer": [
        ("Lover", "Taylor Swift", "🌙 Acoustic Romantic", "Sentuhan musik lembut yang menyentuh intuisi halus dan menyelimuti kehangatan jiwa Cancer."),
        ("Until I Found You", "Stephen Sanchez", "🍷 Vintage Doo-Wop", "Memberikan rasa aman dan romantisme klasik yang menenangkan jiwa Cancer."),
        ("Ocean Eyes", "Billie Eilish", "🌊 Dream Pop Melancholy", "Cocok buat Cancer pas lagi butuh waktu recharge emosi di tempat tenang."),
        ("Say You Won't Let Go", "James Arthur", "💖 Acoustic Ballad", "Alunan gitar lembut yang bikin hati Cancer meleleh dan merasa aman."),
        ("Be Alright", "Dean Lewis", "🌧️ Emotional Folk", "Penawar duka dan pengingat bahwa semua masalah bakal baik-baik saja."),
        ("To The Bone", "Pamungkas", "🎸 Cozy Indie", "Pilihan pas buat Cancer yang lagi pengen dengerin lagu galau estetik."),
        ("Cardigan", "Taylor Swift", "🧶 Soft Cottagecore", "Vibe hangat bagaikan pelukan selimut favorit di hari yang mendung."),
        ("The Night We Met", "Lord Huron", "🌌 Nostalgic Indie", "Melodi sinematik yang memeluk kenangan indah dan intuisi Cancer."),
        ("Glimpse of Us", "Joji", "🎹 Soulful Piano Ballad", "Keheningan nada piano yang menemani kedalaman empati Cancer."),
        ("All I Want", "Kodaline", "🌊 Indie Rock Dreamy", "Alunan hangat yang menenangkan jiwa penyayang Cancer."),
        ("Make You Feel My Love", "Adele", "🎹 Pure Soul Piano", "Ketulusan kasih sayang mendalam yang memberikan rasa aman bagi Cancer."),
        ("Promise", "Laufey", "🌙 Gentle Jazz Ballad", "Kelembutan alunan jazz manis yang memeluk kedamaian batin Cancer."),
        ("Yellow", "Coldplay", "🌼 Warm Acoustic Rock", "Kehangatan ketulusan yang membelai jiwa penyayang Cancer."),
        ("Special", "SZA", "🌸 Soft Emotional RnB", "Penawar rasa cemas yang menguatkan kebaikan batin Cancer."),
        ("Supermarket Flowers", "Ed Sheeran", "🕊️ Emotional Ballad", "Kelembutan empati halus yang melapangkan emosi Cancer."),
    ],
    "leo": [
        ("Run the World (Girls)", "Beyoncé", "👑 Dancehall Pop Slay", "Irama karismatik yang melengkapi pancaran energi percaya diri dan kepemimpinan alami Leo."),
        ("Roar", "Katy Perry", "🦁 Power Pop Anthemic", "Menunjukkan pada dunia bahwa Leo siap bersinar dan tak bisa dihentikan."),
        ("Born This Way", "Lady Gaga", "✨ Electro Pop Pride", "Merayakan keunikan dan rasa percaya diri Leo yang luar biasa tinggi."),
        ("About Damn Time", "Lizzo", "💃 Disco Funk", "Lagu perayaan diri yang bikin Leo tampil pede tanpa beban."),
        ("Firework", "Katy Perry", "🎆 Pop Anthem", "Menyulut percikan inspirasi Leo buat memimpin dan membantu teman."),
        ("Super Shy", "NewJeans", "✨ Catchy K-Pop", "Irama manis yang bikin aura gemas Leo keluar secara alami."),
        ("Shut Up and Dance", "WALK THE MOON", "🕺 Party Pop Anthem", "Cocok buat Leo yang lagi jadi penyemarak suasana rombongan."),
        ("A Sky Full Of Stars", "Coldplay", "🌌 EDM Progressive House", "Melambangkan kehangatan dan sifat dermawan Leo yang bersinar."),
        ("Counting Stars", "OneRepublic", "🗺️ Folk Pop Adventure", "Semangat optimis yang membawa kebahagiaan bagi sekeliling Leo."),
        ("Starboy", "The Weeknd", "🖤 Electropop Dark Mode", "Karisma berkelas yang melengkapi aura anggun Leo."),
        ("Don't Start Now", "Dua Lipa", "🪩 Disco Dance Slay", "Kepercayaan diri tinggi yang mengukuhkan posisi Leo di depan."),
        ("24K Magic", "Bruno Mars", "💎 Glam Funk Anthem", "Gaya mewah berkelas yang pas dengan karisma alami raja panggung Leo."),
        ("Toxic", "Britney Spears", "✨ Iconic Pop Banger", "Daya pikat kuat yang menjadikan Leo pusat perhatian utama."),
        ("Diamonds", "Rihanna", "💎 Radiant Pop", "Kecemerlangan jiwa hangat Leo yang menyinari se sekelilingnya."),
        ("Hips Don't Lie", "Shakira", "💃 Latin Dance Energy", "Keceriaan memukau yang menyulut gairah kepemimpinan Leo."),
    ],
    "virgo": [
        ("Thinking Out Loud", "Ed Sheeran", "🎸 Blue-Eyed Soul", "Harmoni nada rileks yang merapikan pikiran analitis dan menenangkan emosi Virgo."),
        ("ILYSB", "LANY", "🧹 Indie Pop Clean", "Memberikan ketenangan suasana kamar yang rapi dan estetis bagi Virgo."),
        ("Perfect", "Ed Sheeran", "🌸 Romantic Ballad", "Harmoni nada simpel yang pas buat Virgo yang menghargai dedikasi nyata."),
        ("Put Your Records On", "Ritt Momney", "☕ Warm Acoustic Pop", "Merapikan pikiran overthinking Virgo dengan nada-nada rileks menenangkan."),
        ("Line Without a Hook", "Ricky Montgomery", "🌿 Indie Acoustic", "Lagu manis yang pas didengarkan Virgo saat fokus menyelesaikan to-do list."),
        ("Dandelions", "Ruth B", "🌸 Soft Piano Pop", "Melunakkan kecemasan kecil Virgo dengan melodi piano yang indah."),
        ("Slow Dancing in a Burning Room", "John Mayer", "🎸 Blues Rock", "Petikan gitar berkelas yang memanjakan telinga Virgo yang pemilih."),
        ("From The Start", "Laufey", "☕ Bossa Nova Jazz", "Alunan jazz lembut yang menambah ketenangan batin Virgo."),
        ("Softly", "Clairo", "🌸 Bedroom Pop", "Vibe bersih dan tenang yang cocok didengar saat merapikan meja kerja."),
        ("Snooze", "SZA", "🍯 Sweet RnB", "Sentuhan nada manis yang memberikan rileksasi sempurna bagi Virgo."),
        ("Don't Know Why", "Norah Jones", "☕ Soft Acoustic Jazz", "Ketenangan alunan jazz yang melunakkan ketegangan pikiran Virgo."),
        ("Clean", "Taylor Swift", "🧹 Crisp Ambient Pop", "Kerapian suasana batin yang menyegarkan kembali daya analitis Virgo."),
        ("Gravity", "John Mayer", "🎸 Blues Chill", "Alunan gitar stabil yang menjaga kedamaian pikiran Virgo."),
        ("Valentine", "Laufey", "🌸 Romantic Jazz", "Keindahan simpel yang sangat dihargai selera berkelas Virgo."),
        ("Banana Pancakes", "Jack Johnson", "🥞 Sunny Acoustic", "Suasana pagi santai yang memberikan kenyamanan tanpa beban bagi Virgo."),
    ],
    "libra": [
        ("Kill Bill", "SZA", "🌸 Neo-Soul RnB", "Melodi estetik yang menciptakan keharmonisan romantis dan keindahan batin Libra."),
        ("From The Start", "Laufey", "☕ Bossa Nova Jazz", "Alunan lagu manis & elegan yang memanjakan selera estetika tinggi Libra."),
        ("Positions", "Ariana Grande", "💎 RnB Pop Glam", "Menemani fleksibilitas Libra dalam menyeimbangkan berbagai peran kehidupan."),
        ("Snooze", "SZA", "🍯 Sweet RnB", "Alunan nada romantis yang bikin Libra merasa disayang dan dihargai."),
        ("double take", "dhruv", "💖 Soft RnB", "Melodi hangat pas buat Libra yang lagi kasmaran dan jatuh cinta."),
        ("I Wish You Love", "Laufey", "🎷 Romantic Jazz", "Sentuhan jazz manis yang cocok dengan estetika ruangan kamar Libra."),
        ("Kiss Me More", "Doja Cat ft. SZA", "🪩 Disco Pop", "Lagu flirty ceria yang membuat suasana hati Libra makin berbinar."),
        ("we can't be friends", "Ariana Grande", "✨ Synth Melancholy", "Harmoni cantik yang menenangkan gejolak emosi Libra."),
        ("Cruel Summer", "Taylor Swift", "☀️ Summer Pop Anthem", "Semangat ceria yang mempercantik suasana hari Libra."),
        ("WILDFLOWER", "Billie Eilish", "🌿 Soft Acoustic Soul", "Keindahan nada akustik yang pas dengan selera seni Libra."),
        ("Sofia", "Clairo", "🌸 Aesthetic Indie Pop", "Keselarasan melodi manis yang memanjakan rasa seni tinggi Libra."),
        ("Feather", "Sabrina Carpenter", "🪶 Breezy Pop", "Keindahan ritme ringan yang membebaskan Libra dari rasa ragu."),
        ("Style", "Taylor Swift", "💎 Glam Pop Anthem", "Keseimbangan gaya fashionable yang mempercantik aura anggun Libra."),
        ("Video Games", "Lana Del Rey", "🍷 Vintage Dream Pop", "Estetika sinematik romantis yang sangat diminati jiwa seni Libra."),
        ("into you", "Ariana Grande", "✨ Smooth Dance Pop", "Getaran asmara manis yang memikat suasana romantis Libra."),
    ],
    "scorpio": [
        ("Starboy", "The Weeknd ft. Daft Punk", "🖤 Electropop Dark Mode", "Alunan nada misterius dan intens yang selaras dengan daya pikat dan intuisi tajam Scorpio."),
        ("Do I Wanna Know?", "Arctic Monkeys", "🎸 Indie Rock Moody", "Ritme bass yang dalam sesuai dengan gairah dan privasi Scorpio."),
        ("bad guy", "Billie Eilish", "🕶️ Minimal Bass Pop", "Menunjukkan sisi tangguh Scorpio yang gak mempan diintimidasi siapapun."),
        ("Sweater Weather", "The Neighbourhood", "🌧️ Dark Indie Rock", "Atmosfer moody eksklusif yang sangat pas dengan zona nyaman Scorpio."),
        ("The Hills", "The Weeknd", "🍷 Dark RnB", "Lagu intens yang menemani intuisi Scorpio dalam membaca niat orang."),
        ("Demons", "Imagine Dragons", "🖤 Atmospheric Rock", "Mengekspresikan kedalaman emosi Scorpio yang jarang ditunjukkan ke orang luar."),
        ("Unholy", "Sam Smith ft. Kim Petras", "🔥 Dramatic Dark Pop", "Sentuhan musik dramatis yang menambah karisma misterius Scorpio."),
        ("Creep", "Radiohead", "🎸 Alternative Classic", "Kedalaman rasa yang menghargai ketulusan di balik sikap tertutup Scorpio."),
        ("Swim", "Chase Atlantic", "🌊 Dark Wave RnB", "Irama memikat yang menambah kesan eksklusif pada Scorpio."),
        ("CHIHIRO", "Billie Eilish", "🌌 Atmospheric Electronic", "Atmosfer musik mendalam yang memanjakan intuisi tajam Scorpio."),
        ("Summertime Sadness", "Lana Del Rey", "🍷 Moody Dramatic Pop", "Kedalaman emosi kuat yang menyatu indah dengan jiwa intim Scorpio."),
        ("Call Out My Name", "The Weeknd", "🖤 Soulful Dark RnB", "Keteguhan komitmen mendalam yang melukiskan ketulusan Scorpio."),
        ("R U Mine?", "Arctic Monkeys", "🎸 Heavy Indie Rock", "Gairah intens yang melengkapi dorongan fokus Scorpio."),
        ("you should see me in a crown", "Billie Eilish", "👑 Dark Minimal Pop", "Ketangguhan mental yang membentengi Scorpio dari gangguan luar."),
        ("Daddy Issues", "Neighborhood", "🌧️ Atmospheric Indie", "Ketajaman batin yang membaca makna tersembunyi di sekitar Scorpio."),
    ],
    "sagittarius": [
        ("A Sky Full Of Stars", "Coldplay", "🌌 EDM Progressive House", "Irama energik yang membebaskan jiwa petualang dan optimisme ceria Sagittarius."),
        ("Counting Stars", "OneRepublic", "🗺️ Folk Pop Adventure", "Menyulut semangat berpetualang dan menjelajahi hal-hal baru tanpa ragu."),
        ("Riptide", "Vance Joy", "🏖️ Indie Folk Upbeat", "Lagu santai bernuansa pantai yang membebaskan Sagittarius dari rasa kaku."),
        ("On Top Of The World", "Imagine Dragons", "🏔️ Indie Pop Adventure", "Bahan bakar semangat Sagittarius buat menatap masa depan dengan senyuman."),
        ("Electric Feel", "MGMT", "⚡ Synth Pop", "Energi unik yang memicu rasa humor dan ide-ide jahil Sagittarius."),
        ("Dog Days Are Over", "Florence + The Machine", "🥁 Energetic Folk", "Pelepasan stres bebas rasa terkungkung ala jiwa mbolang Sagittarius."),
        ("Viva La Vida", "Coldplay", "🎻 Symphony Rock", "Alunan simfoni megah yang mengiringi langkah berani Sagittarius."),
        ("Wake Me Up", "Avicii", "🌾 Country EDM Anthem", "Optimisme tinggi yang menginspirasi keberanian langkah Sagittarius."),
        ("Pumped Up Kicks", "Foster The People", "🎸 Indie Pop Upbeat", "Irama santai yang menyegarkan suasana perjalanan Sagittarius."),
        ("Walking On A Dream", "Empire of the Sun", "🚀 Synth Fantasy", "Daya imajinasi luas yang mendukung kebebasan berpikir Sagittarius."),
        ("The Nights", "Avicii", "🌌 Upbeat Folk EDM", "Semangat hidup bebas yang membakar petualangan Sagittarius."),
        ("Adventure of a Lifetime", "Coldplay", "🐵 Funky Pop Rock", "Keceriaan eksplorasi hal baru yang sangat disukai Sagittarius."),
        ("Pompeii", "Bastille", "🏛️ Anthemic Indie Rock", "Dorongan optimisme kuat yang melipatgandakan semangat Sagittarius."),
        ("I Will Wait", "Mumford & Sons", "🌾 Folk Banjo Energy", "Ketahanan jiwa bebas yang menyulut semangat pantang menyerah Sagittarius."),
        ("Shotgun", "George Ezra", "☀️ Sunny Folk Pop", "Kegembiraan perjalanan terbuka yang menyegarkan jiwa mbolang Sagittarius."),
    ],
    "capricorn": [
        ("Counting Stars", "OneRepublic", "💼 Pop Rock Hustle", "Bahan bakar musik berkelas yang menemani konsentrasi dan ambisi kerja keras Capricorn."),
        ("Lose Yourself", "Eminem", "🎯 Hip Hop Focus", "Bahan bakar dorongan konsentrasi tinggi Capricorn pas mengejar target."),
        ("Hall of Fame", "The Script", "🏆 Inspirational Rock", "Pengingat bahwa dedikasi dan disiplin Capricorn bakal berbuah manis."),
        ("Empire State of Mind", "Jay-Z ft. Alicia Keys", "🏙️ City Hustle Anthem", "Vibe sukses perkotaan yang membakar jiwa kepemimpinan Capricorn."),
        ("Remember The Name", "Fort Minor", "💪 Focus Anthem", "Penguat ketahanan fisik & mental Capricorn pas menghadapi masa lembur."),
        ("High Hopes", "Panic! At The Disco", "🚀 Ambition Pop", "Menunjukkan bahwa Capricorn selalu punya standar tinggi dalam karirnya."),
        ("Can't Hold Us", "Macklemore & Ryan Lewis", "⚡ Power Hip Hop", "Lagu perayaan saat pencapaian Capricorn berhasil direalisasikan."),
        ("The Scientist", "Coldplay", "🎹 Analytical Piano", "Melodi tenang yang mendampingi pemikiran strategis Capricorn."),
        ("Eye of the Tiger", "Survivor", "🏆 Classic Hustle Anthem", "Semangat pantang menyerah yang memperkokoh karakter Capricorn."),
        ("Believer", "Imagine Dragons", "⚡ Power Rock", "Ketangguhan mental yang membentengi Capricorn dalam mengatasi hambatan."),
        ("POWER", "Kanye West", "👑 Executive Hip Hop", "Wibawa keberhasilan yang mendampingi kerja keras Capricorn."),
        ("Superheroes", "The Script", "🏆 Rock Motivation", "Apresiasi tinggi atas dedikasi dan ketangguhan tanpa lelah Capricorn."),
        ("In The End", "Linkin Park", "🎸 Heavy Rock Focus", "Ketahanan mental Capricorn dalam menyelesaikan tantangan besar."),
        ("Clocks", "Coldplay", "🎹 Piano Precision", "Ketelitian ritme kerja yang selaras dengan keteraturan Capricorn."),
        ("Don't You Worry Child", "Swedish House Mafia", "🌌 Progressive Anthem", "Kepastian sukses jangka panjang yang menenangkan pikiran Capricorn."),
    ],
    "aquarius": [
        ("Heat Waves", "Glass Animals", "🚀 Psychedelic Pop Synth", "Sentuhan beat futuristik yang membebaskan daya imajinasi out of the box Aquarius."),
        ("Blinding Lights", "The Weeknd", "🤖 Synthwave Retro", "Energi unik bernuansa masa depan yang pas dengan visi Aquarius."),
        ("Get Lucky", "Daft Punk", "🧪 Disco Funk Fusion", "Eksperimen nada ceria yang membebaskan daya imajinasi Aquarius."),
        ("Midnight City", "M83", "🌃 Electronic Synth", "Atmosfer malam perkotaan yang pas buat pikiran visioner Aquarius."),
        ("Space Song", "Beach House", "🌌 Cosmic Dream Pop", "Menemani momen menyendiri Aquarius pas lagi butuh space dari sosmed."),
        ("Starman", "David Bowie", "🚀 Space Rock Classic", "Lagu kebangsaan buat jiwa orisinal Aquarius yang beda dari orang lain."),
        ("Stargazing", "Travis Scott", "🪐 Futuristic Trap", "Sentuhan beat futuristik yang memanjakan imajinasi Aquarius."),
        ("Harder Better Faster Stronger", "Daft Punk", "🤖 Cybernetic Electro", "Irama unik yang mendukung efisiensi ide-ide Aquarius."),
        ("Feel Good Inc.", "Gorillaz", "🧪 Alternative Synth", "Gaya orisinal yang pas didengarkan saat Aquarius mengeksplorasi hobi."),
        ("The Less I Know The Better", "Tame Impala", "🕺 Psychedelic Disco", "Alunan retro catchy yang menyegarkan pikiran mandiri Aquarius."),
        ("Talk", "Coldplay", "🤖 Electronic Rock Synth", "Visi unik yang melompati zaman dalam pikiran Aquarius."),
        ("Feels Like We Only Go Backwards", "Tame Impala", "🚀 Psychedelic Wave", "Daya imajinasi abstrak yang melapangkan wawasan Aquarius."),
        ("Sit Next to Me", "Foster The People", "🧪 Chill Synth Pop", "Kesan santai tapi unik yang melengkapi komunikasi Aquarius."),
        ("Clint Eastwood", "Gorillaz", "🎧 Trip Hop Classic", "Pendekatan inovatif yang beda dari kebiasaan orang awam."),
        ("One More Time", "Daft Punk", "🪩 Cyber House Anthem", "Keceriaan ekspresi bebas yang sangat disukai jiwa visioner Aquarius."),
    ],
    "pisces": [
        ("All I Want", "Kodaline", "🌊 Indie Rock Dreamy", "Harmoni sinematik impian yang menemani momen melamun estetik dan kedalaman empati Pisces."),
        ("Glimpse of Us", "Joji", "🎹 Soulful Piano Ballad", "Menyentuh perasaan halus Pisces dan intuisi artistiknya yang pekat."),
        ("Die With A Smile", "Lady Gaga & Bruno Mars", "✨ Classic Soul Ballad", "Perpaduan sinematik romantis yang pas dengan mimpi-mimpi indah Pisces."),
        ("Past Lives", "sapientdream", "🌌 Ambient Dream Pop", "Menenangkan hati Pisces dan menemani momen melamun estetik di jendela."),
        ("Sparks", "Coldplay", "🌙 Soft Acoustic", "Alunan gitar akustik hangat yang menyejukkan perasaan sensitif Pisces."),
        ("As the World Caves In", "Matt Maltese", "🍷 Dramatic Ballad", "Lagu dramatis bernuansa sinematik yang sangat disukai jiwa seni Pisces."),
        ("Chasing Pavements", "Adele", "☔ Soulful Emotional", "Mengekspresikan ketulusan kasih sayang Pisces saat mencintai seseorang."),
        ("everything i wanted", "Billie Eilish", "🌊 Dreamy Soft Vocal", "Kelembutan vokal yang menyerap seluruh kehangatan intuisi Pisces."),
        ("Apocalypse", "Cigarettes After Sex", "🌙 Ambient Slowcore", "Melodi sinematik manis yang memanjakan kepekaan emosional Pisces."),
        ("golden hour", "JVKE", "🎹 Aesthetic Piano", "Keindahan nada piano yang membimbing imajinasi indah Pisces."),
        ("Myth", "Beach House", "🌌 Dreamy Ambient", "Ketenangan tempat perlindungan emosi bagi kehalusan jiwa Pisces."),
        ("Young and Beautiful", "Lana Del Rey", "🍷 Orchestra Romance", "Keindahan sinematik megah yang memeluk mimpi-mimpi indah Pisces."),
        ("Fix You", "Coldplay", "🎹 Soulful Healing Rock", "Kehangatan pelukan musik yang menyembuhkan perasaan Pisces."),
        ("SLOW DANCING IN THE DARK", "Joji", "🌌 Dramatic Synth Ballad", "Kedalaman empati seni yang menyejukkan perasaan Pisces."),
        ("ocean eyes", "Billie Eilish", "🌊 Soft Vocal Dream", "Alunan suara teduh yang membawa kedamaian alami bagi Pisces."),
    ],
}
AI_HOROSCOPE_CACHE = {}


def get_bank_horoscope(sign_key, cosmic):
    from modules.zodiak.data import generate_dynamic_ratings

    sign_key = sign_key.lower() if sign_key.lower() in HOROSCOPE_BANK else "aries"
    readings = HOROSCOPE_BANK[sign_key]
    cosmic_signature = f"{cosmic['date']}_{cosmic['moon_phase']}_{cosmic['weather']}_{sign_key}_reading"
    seed = hashlib.md5(cosmic_signature.encode()).hexdigest()
    item = readings[int(seed[:6], 16) % len(readings)]
    moon_fmt = f"{cosmic['moon_emoji']} {cosmic['moon_phase']}"
    weather_fmt = cosmic["weather"]
    return {
        "summary": item["summary"].format(moon_phase=moon_fmt, weather=weather_fmt),
        "love": item["love"].format(moon_phase=moon_fmt, weather=weather_fmt),
        "career": item["career"].format(moon_phase=moon_fmt, weather=weather_fmt),
        "health": item["health"].format(moon_phase=moon_fmt, weather=weather_fmt),
        "ratings": generate_dynamic_ratings(sign_key, cosmic),
    }


def get_fallback_horoscope(sign_key, cosmic):
    fallback_res = get_bank_horoscope(sign_key, cosmic)
    fallback_res["youtube_track"] = get_daily_youtube_track(sign_key, cosmic)
    return fallback_res


def get_daily_horoscope(sign_key, cosmic):
    sign_key = sign_key.lower()
    date_str = cosmic.get("date", "")
    cache_key = f"{sign_key}_{date_str}"
    if cache_key in AI_HOROSCOPE_CACHE:
        return AI_HOROSCOPE_CACHE[cache_key].copy()
    is_allowed, notice = check_ai_quota()
    if not is_allowed:
        fallback_res = get_fallback_horoscope(sign_key, cosmic)
        fallback_res["ai_notice"] = notice
        fallback_res["is_ai_quota_exceeded"] = True
        return fallback_res
    api_key = get_openrouter_api_key()
    if not api_key:
        return get_fallback_horoscope(sign_key, cosmic)
    from modules.zodiak.data import ZODIAC_DATA, generate_dynamic_ratings, transit_lines

    if sign_key not in ZODIAC_DATA:
        return get_fallback_horoscope(sign_key, cosmic)
    sign_name = ZODIAC_DATA[sign_key]["name"]
    ratings = generate_dynamic_ratings(sign_key, cosmic)
    moon_fmt = f"{cosmic.get('moon_emoji', '')} {cosmic.get('moon_phase', '')}"
    prompt = f"""Kamu adalah pakar astrologi profesional yang ramah, hangat, dan berbahasa Indonesia gaul/modern ala anak muda (Gen Z / santai dan natural). 
Tuliskan ramalan harian lengkap, 3 kelebihan kosmik hari ini, 3 kekurangan/tantangan kosmik hari ini, dan rekomendasi lagu Vibe Kosmik yang cocok untuk zodiak **{sign_name}** pada hari ini ({date_str}).
Kondisi Kosmik Hari Ini:
- Fase Bulan: {moon_fmt} ({cosmic.get('moon_illumination', 0)}%)
Posisi planet hari ini (zodiak tropis, rumah dihitung dari {sign_name}):
{transit_lines(sign_key, cosmic)}
Skor energi hari ini (sudah dihitung dari posisi planet, jangan diubah): cinta {ratings['love']}%, karier {ratings['career']}%, kesehatan {ratings['health']}%.
Dasarkan ramalan pada posisi planet di atas: sebut minimal satu planet dan rumahnya di tiap bagian, dan sesuaikan nada tiap bagian dengan skornya (tinggi = lancar, rendah = perlu hati-hati). Sebut aspek planet paling ketat hari ini di `summary`. Kalau ada Bulan void-of-course hari ini, sarankan tidak memulai hal penting di jam itu. Kalau ada planet stasioner, sebut efeknya di bagian yang relevan.
1. `summary`: Ringkasan aura dan vibe harian {sign_name} secara umum dari posisi Matahari, Bulan, dan fase bulan. (2-3 kalimat) yang unik dan gen z banget bahasanya.
2. `love`: Ramalan / vibe asmara & percintaan untuk single maupun berpasangan. (2-3 kalimat) yang unik dan gen z banget bahasanya.
3. `career`: Ramalan / vibe karir, studi, keuangan, dan produktivitas. (2-3 kalimat) yang unik dan gen z banget bahasanya.
4. `health`: Ramalan / vibe kesehatan fisik, emosional, dan tips self-care. (2-3 kalimat) yang unik dan gen z banget bahasanya.
5. `strengths`: Array 3 kelebihan/keunggulan energi zodiak {sign_name} hari ini murni analisis AI (contoh: ["Intuisi Super Tajam", "Komunikasi Persuasif", "Fokus Eksekusi Tinggi"]).
6. `weaknesses`: Array 3 kekurangan/tantangan/hal yang perlu diwaspadai zodiak {sign_name} hari ini murni analisis AI (contoh: ["Gampang Overthinking", "Rentan Kecapekan", "Impulsif Belanja"]).
7. `music_title`: Judul 1 lagu populer/nyata (Indonesia atau Barat) yang secara murni kamu pilihkan bebas berdasarkan analisis AI atas vibe kosmik ({moon_fmt} dan posisi planet hari ini) untuk zodiak {sign_name} hari ini (bebas tentukan lagu apapun yang paling pas).
8. `music_artist`: Nama penyanyi / band pencipta lagu tersebut.
9. `music_genre`: Genre musik lagu tersebut (contoh: Indie Pop, Chill R&B, Synthwave, Lofi Beats, Pop Rock, dll).
10. `music_reason`: 1-2 kalimat alasan seru & mendalam kenapa lagu ini sangat cocok menyelaraskan mood & vibe kosmik {sign_name} dengan kondisi bulan ({moon_fmt}) dan posisi planet hari ini.
Format output HARUS berupa JSON valid persis dengan struktur berikut (tanpa teks/markdown lain):
{{ 
  "summary": "...",
  "love": "...",
  "career": "...",
  "health": "...",
  "strengths": ["...", "...", "..."],
  "weaknesses": ["...", "...", "..."],
  "music_title": "...",
  "music_artist": "...",
  "music_genre": "...",
  "music_reason": "..."
}} """
    try:
        parsed = ask_openrouter(api_key, "Kamu adalah ahli astrologi berpengalaman yang memberikan ramalan zodiak dan rekomendasi lagu musik dengan gaya bahasa Indonesia yang natural, hangat, santai, dan modern. Kembalikan respons HANYA dalam format JSON valid.", prompt, 0.8, timeout=8)
        if parsed is not None:
            if all(k in parsed for k in ["summary", "love", "career", "health"]):
                z_info = ZODIAC_DATA[sign_key]
                parsed["ratings"] = ratings
                if "strengths" in parsed and isinstance(parsed["strengths"], list):
                    parsed["strengths"] = [
                        str(s).strip()
                        for s in parsed["strengths"]
                        if str(s).strip()
                    ][:4]
                else:
                    parsed["strengths"] = z_info["strengths"]
                if "weaknesses" in parsed and isinstance(
                    parsed["weaknesses"], list
                ):
                    parsed["weaknesses"] = [
                        str(w).strip()
                        for w in parsed["weaknesses"]
                        if str(w).strip()
                    ][:4]
                else:
                    parsed["weaknesses"] = z_info["weaknesses"]
                title = parsed.get("music_title", "Cosmic Vibe")
                artist = parsed.get("music_artist", "Astrology AI")
                genre = parsed.get("music_genre", "✨ Cosmic Vibe")
                vibe_reason = parsed.get(
                    "music_reason",
                    "Lagu ini dipilihkan kosmik untuk menyelaraskan energi harianmu.",
                )
                query = f"{title} {artist}"
                youtube_url = f"https://music.youtube.com/search?q={requests.utils.quote(query)}"
                parsed["youtube_track"] = {
                    "title": title,
                    "artist": artist,
                    "genre": genre,
                    "vibe_reason": vibe_reason,
                    "query": query,
                    "youtube_url": youtube_url,
                }
                parsed["ai_notice"] = None
                parsed["is_ai_quota_exceeded"] = False
                increment_ai_quota()
                for stale_key in [key for key in AI_HOROSCOPE_CACHE if not key.endswith("_" + date_str)]:
                    del AI_HOROSCOPE_CACHE[stale_key]
                AI_HOROSCOPE_CACHE[cache_key] = parsed
                return parsed
    except Exception:
        pass
    return get_fallback_horoscope(sign_key, cosmic)


def get_daily_youtube_track(sign_key, cosmic):
    sign_key = sign_key.lower()
    tracks = MUSIC_BANK.get(sign_key, MUSIC_BANK["aries"])
    cosmic_signature = f"{cosmic['date']}_{cosmic['moon_phase']}_{cosmic['weather']}_{sign_key}_music"
    seed = hashlib.md5(cosmic_signature.encode()).hexdigest()
    title, artist, genre, vibe_reason = tracks[int(seed[:6], 16) % len(tracks)]
    query = f"{artist} {title} Official Video"
    return {
        "title": title,
        "artist": artist,
        "genre": genre,
        "vibe_reason": vibe_reason,
        "query": query,
        "youtube_url": f"https://music.youtube.com/search?q={requests.utils.quote(query)}",
    }


AI_COMPATIBILITY_CACHE = {}
AI_MODE_FIELDS = ["status", "summary", "strengths", "challenges"]


def merge_ai_modes(modes_data, ai_modes):
    for mode_key in ["romance", "friendship", "work"]:
        if mode_key in ai_modes and mode_key in modes_data:
            for field in AI_MODE_FIELDS:
                if field in ai_modes[mode_key]:
                    modes_data[mode_key][field] = ai_modes[mode_key][field]


def get_ai_compatibility_modes(
    s1_key, s2_key, z1_name, elem_one, z2_name, elem_two, modes_data, aspect_name, chart_key=None
):
    s1_key = s1_key.lower()
    s2_key = s2_key.lower()
    cache_key = chart_key or f"{s1_key}_{s2_key}"
    if cache_key in AI_COMPATIBILITY_CACHE:
        merge_ai_modes(modes_data, AI_COMPATIBILITY_CACHE[cache_key])
        return modes_data
    is_allowed, notice = check_ai_quota()
    if not is_allowed:
        modes_data["ai_notice"] = notice
        modes_data["is_ai_quota_exceeded"] = True
        return modes_data
    api_key = get_openrouter_api_key()
    if not api_key:
        return modes_data
    love_score = modes_data.get("romance", {}).get("score", 80)
    friend_score = modes_data.get("friendship", {}).get("score", 80)
    work_score = modes_data.get("work", {}).get("score", 80)
    prompt = f"""Kamu adalah pakar astrologi dan dinamika hubungan interpersonal yang ramah, hangat, dan berbahasa Indonesia santai, natural, dan modern (ala Gen Z / anak muda) tanpa kaku.
Analisis kecocokan hubungan antara 2 zodiak berikut:
- Zodiak 1: **{z1_name}** (Elemen {elem_one})
- Zodiak 2: **{z2_name}** (Elemen {elem_two})
- Dasar perhitungan: {aspect_name}
Skor Kecocokan:
- Pasangan (Asmara/Romance): {love_score}%
- Sahabat (Pertemanan/Friendship): {friend_score}%
- Rekan Kerja (Profesional/Work): {work_score}%
Tuliskan analisis yang natural, ramah, dan mengalir untuk 3 mode hubungan tersebut:
1. `romance`: Pasangan/Asmara
2. `friendship`: Sahabat/Bestie
3. `work`: Rekan Kerja/Profesional
Format output HARUS berupa JSON valid persis dengan struktur berikut (tanpa markdown/teks tambahan):
{{ 
  "romance": {{ 
    "status": "...", 
    "summary": "...", 
    "strengths": ["...", "...", "..."], 
    "challenges": ["...", "..."]
  }} ,
  "friendship": {{ 
    "status": "...",
    "summary": "...",
    "strengths": ["...", "...", "..."],
    "challenges": ["...", "..."]
  }} ,
  "work": {{ 
    "status": "...",
    "summary": "...",
    "strengths": ["...", "...", "..."],
    "challenges": ["...", "..."]
  }} 
}} """
    try:
        parsed = ask_openrouter(api_key, "Kamu adalah pakar astrologi dan hubungan interpersonal yang memberikan analisis kecocokan zodiak dengan gaya bahasa Indonesia yang natural, hangat, santai, dan modern. Kembalikan respons HANYA dalam format JSON valid.", prompt, 0.7)
        if parsed is not None:
            if all(k in parsed for k in ["romance", "friendship", "work"]):
                increment_ai_quota()
                modes_data["ai_notice"] = None
                modes_data["is_ai_quota_exceeded"] = False
                if len(AI_COMPATIBILITY_CACHE) >= 500:
                    AI_COMPATIBILITY_CACHE.pop(next(iter(AI_COMPATIBILITY_CACHE)))
                AI_COMPATIBILITY_CACHE[cache_key] = parsed
                if s1_key != s2_key and not chart_key:
                    AI_COMPATIBILITY_CACHE[f"{s2_key}_{s1_key}"] = parsed
                merge_ai_modes(modes_data, parsed)
                return modes_data
    except Exception:
        pass
    return modes_data
