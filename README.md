# privcache-lab — coded caching riêng tư nhu cầu: riêng tư rẻ ở ngưỡng, đắt ở cơ chế ngây thơ

Mô phỏng chính xác quy mô nhỏ bài toán của **Demand-Private Coded
Caching in the Large-Cache Regime** (Yangbo Xu, Daming Cao, Xiaoyi
Chen, Yinfei Xu, [arXiv:2612.34606](https://arxiv.org/abs/2612.34606),
nộp 21/12/2026). Chỉ đọc abstract nên đây là **tái dựng tường minh**,
không phải tái lập bài báo. Abstract công bố: server giữ N file, K
người dùng không thông đồng, cache chuẩn hoá M mỗi người, nhu cầu của
từng người phải riêng tư với mọi người còn lại. Với N, K ≥ 3, tốc độ
phát tối ưu bằng cận cut-set một người dùng `1 − M/N` khi và chỉ khi
`M ≥ N[1+(K−1)(N−1)]/[1+K(N−1)]`; đoạn tuyến tính kề dưới ngưỡng cũng
được xác định, nên với N = K = 3 tradeoff chính xác được biết từ
M = 27/19 tới 3 với điểm gãy 15/7. Xây dựng dùng biến đổi khả nghịch
ngẫu nhiên trên gói cache cộng nhiễu mã MDS giữa các lớp kề, riêng tư
cho toàn bộ quan sát của mỗi người dùng kể cả ma trận giải mã công
khai (kết quả tác giả công bố, chưa tái lập ở đây; abstract không cho
R tại M = 27/19).

Mô hình ở đây: hình học ngưỡng bằng `Fraction` chính xác đối chiếu
bao lồi MAN (Maddah-Ali–Niesen) không riêng tư và phát không mã;
mô phỏng MAN trên trường hữu hạn N = K = 3, 4 kiểm chứng giải mã mọi
vector nhu cầu; **audit riêng tư chính xác** — liệt kê mọi nội dung
file trên GF(p), quan sát của một người dùng là cache của mình cộng
giá trị broadcast đã bỏ nhãn (giả định thuận lợi nhất cho scheme),
tính posterior chính xác trên nhu cầu của người khác; ba scheme che
tường minh (khoá tập con, one-time-pad unicast, phát coded không phụ
thuộc nhu cầu) audit cùng cách kèm chi phí bộ nhớ/tốc độ.

## Phát hiện chính (quy mô nhỏ, kiểm chứng được)

- **Phí riêng tư ở ngưỡng cut-set rất nhỏ và có công thức gọn.** MAN
  không riêng tư chạm cận `1 − M/N` từ M = N(K−1)/K (t = K−1); riêng
  tư đẩy ngưỡng lên M\* = N[1+(K−1)(N−1)]/[1+K(N−1)]. Chênh lệch khi
  N = K đúng bằng `1/(N²−N+1)`: N = K = 3 phí 1/7 file (M 2 → 15/7,
  R tại ngưỡng 2/7), N = K = 10 phí 1/91, N = K = 100 phí 1/9901.
  Nhưng bất đối xứng cắn hai chiều: K cố định, N lớn thì M\*/N →
  (K−1)/K; N cố định, K lớn thì M\* → N (N = 3, K = 1000: M\* =
  2,997 — gần như cache toàn bộ thư viện mới đạt cut-set riêng tư).
- **Trong [2, 15/7) với N = K = 3, tốc độ tối ưu không riêng tư đã là
  cut-set nhưng riêng tư thì chưa** — toàn bộ khoảng này là "vùng phí
  riêng tư" thuần. Tại M = 2, MAN đạt R = 1/3 = cut-set; abstract nói
  riêng tư cần M ≥ 15/7 mới đạt 2/7.
- **MAN rò rỉ đo được dù đã bỏ nhãn.** Audit chính xác t = 1: entropy
  posterior về nhu cầu hai người còn lại 3,068 bit trên GF(2) và
  3,011 bit trên GF(3) so với prior 3,170 bit; support posterior
  trung bình 8,56/9 (GF(2)) và 8,41/9 (GF(3)), chỉ 55,6%/40,7% quan
  sát còn đủ mọi khả năng, nhưng không bao giờ xác định duy nhất.
  Trường càng lớn rò càng nhiều (giá trị cache trùng nhau càng hiếm
  nên càng ít mơ hồ che). Ngược lại t = 2 (một message XOR duy nhất)
  phân phối quan sát **không phụ thuộc** nhu cầu người khác — riêng
  tư hoàn hảo ở mức phân phối, vẫn tại R = 1/3.
- **Riêng tư phân phối chưa đủ: còn phải giải mã được mà không biết
  nhu cầu người khác.** Che mỗi message bằng khoá cache bởi đúng các
  thành viên của tập con (thêm M = 2/3, R = 1 tại t = 1) cho audit
  riêng tư hoàn hảo, nhưng người dùng không biết trừ subfile nào khỏi
  XOR: số ứng viên cho subfile thiếu bằng số giá trị phân biệt trong
  cache của mình — trên GF(101) có 3 ứng viên với xác suất 97,1%,
  đoán đúng chỉ 33,8%. Nhận diện ứng viên bằng parity thì lộ đúng
  nhu cầu người kia. Đây là nút thắt mà biến đổi ngẫu nhiên + nhiễu
  MDS của bài báo phải gỡ: giải mã được mà quan sát không đổi phân
  phối.
- **Scheme riêng tư ngây thơ đắt gấp 3–4,5 lần tối ưu.** One-time-pad
  unicast (riêng tư + giải mã được): điểm (M, R) = (5/3, 2), (7/3, 1);
  bao lồi tại M = 15/7 cho R = 9/7 ≈ 1,286 so với tối ưu riêng tư
  2/7 — gấp 4,5 lần. Phát coded không phụ thuộc nhu cầu (mỗi file
  broadcast tổ hợp Vandermonde, hệ số công khai; kiểm chứng hạng
  giải mã) tốt hơn nhờ không tốn bộ nhớ pad: (1, 2), (2, 1), bao lồi
  đúng bằng tốc độ không mã `3 − M`, tại 15/7 cho 6/7 — vẫn gấp 3 lần
  tối ưu. Lợi ích coded gain biến mất hoàn toàn nếu broadcast không
  được phụ thuộc nhu cầu; xây dựng của bài báo khôi phục toàn bộ lợi
  ích đó chỉ với phí bộ nhớ 1/7.
- **Tận dụng nhu cầu trùng lặp tự nó là kênh rò.** MAN t = 1 chỉ gửi
  message cho cặp nhu cầu khác nhau: kỳ vọng 2,0 message (uniform)
  hoặc 1,785 (lệch 6/3/2) so với worst-case 3, nhưng số message bằng
  0 (xác suất 1/9 uniform, 18,9% lệch) cho người dùng biết chắc cả
  hai người còn lại đòi cùng file với mình. Tốc độ thích ứng theo nhu
  cầu và riêng tư nhu cầu xung đột trực tiếp qua độ dài broadcast.

## Chạy

```bash
python3 -m unittest discover -s tests   # 22 test
python3 -m benchmarks.bench             # 8 bảng
```

Thư viện chuẩn thuần (`fractions`, `itertools`, `math`).

## English summary

Exact small-scale reconstruction of demand-private coded caching
(arXiv:2612.34606, abstract only). The privacy premium at the cut-set
frontier is tiny and closed-form: MAN touches `1 − M/N` at
M = N(K−1)/K, privacy pushes the threshold to
N[1+(K−1)(N−1)]/[1+K(N−1)], a gap of exactly `1/(N²−N+1)` when
N = K (1/7 at N = K = 3), while K → ∞ at fixed N forces M\* → N.
An exact finite-field privacy audit (all contents enumerated, labels
stripped) shows MAN at t = 1 leaks (posterior entropy 3.011–3.068 of
3.170 bits) but is distribution-private at t = 2; subset-key masking
is distribution-private yet undecodable without demand labels (3
candidates with probability 97.1% over GF(101), and identifying the
candidate reveals the other demand). Naive private schemes are 3–4.5×
off optimal at M = 15/7: one-time-pad unicast hull gives R = 9/7,
demand-oblivious coded delivery collapses to the uncoded rate
`3 − M` (R = 6/7) versus the optimal private 2/7. Exploiting repeated
demands leaks through broadcast length itself.
