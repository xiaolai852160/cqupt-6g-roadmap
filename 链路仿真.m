%% 链路仿真.m —— QPSK 在 AWGN 信道下的星座图与误码率曲线
%  用途：职业生涯规划大赛材料「附录图 1」的生成脚本
%  运行：把本文件放在任意目录，在 MATLAB 里直接按 F5（约 20 秒）
%  作者：（填你的名字）    日期：2026-12-02    版本：v1

clear; clc; close all;
rng(20261202);                  % 固定随机种子，保证结果可复现

N      = 400000;                % 每个 Eb/N0 点的比特数
EbN0   = 0:2:10;                % 信噪比扫描范围 (dB)

%% ---------------- 1. 调制与加噪的工具函数
qpsk_mod = @(b) ((b(1:2:end)*2-1) + 1j*(b(2:2:end)*2-1)) / sqrt(2);

%% ---------------- 2. 主循环：每个信噪比跑一次蒙特卡洛
ber = zeros(size(EbN0));
for k = 1:numel(EbN0)
    bits = randi([0 1], N, 1);
    tx   = qpsk_mod(bits);

    % QPSK 每符号 2 bit，故 Es/N0 = 2 * Eb/N0；复噪声每个维度方差为 N0/2
    EsN0  = 2 * 10^(EbN0(k)/10);
    sigma = sqrt(1/EsN0/2);
    rx    = tx + sigma*(randn(size(tx)) + 1j*randn(size(tx)));

    bits_hat = zeros(N, 1);
    bits_hat(1:2:end) = real(rx) > 0;
    bits_hat(2:2:end) = imag(rx) > 0;
    ber(k) = mean(bits ~= bits_hat);
end

% 理论值：QPSK 的误比特率 = Q(sqrt(2Eb/N0))
ber_th = 0.5*erfc(sqrt(10.^(EbN0/10)));

%% ---------------- 3. 星座图（10 dB）
bits = randi([0 1], 260, 1);
tx   = qpsk_mod(bits);
EsN0  = 2 * 10^(10/10);
sigma = sqrt(1/EsN0/2);
rx_c  = tx + sigma*(randn(size(tx)) + 1j*randn(size(tx)));

figure('Color','w','Position',[100 100 1200 480]);

subplot(1,2,1);
plot(real(rx_c), imag(rx_c), 'o', 'Color',[0 0.54 0.54], ...
     'MarkerFaceColor',[0 0.54 0.54], 'MarkerSize',5);
hold on;
ideal = [1 1; 1 -1; -1 1; -1 -1]/sqrt(2);
plot(ideal(:,1), ideal(:,2), 'o', 'Color',[0.04 0.18 0.35], ...
     'MarkerSize',9, 'LineWidth',1.6);
xlabel('同相分量 I'); ylabel('正交分量 Q');
title('QPSK 星座图（Eb/N0 = 10 dB，260 符号）');
axis equal; grid on; box on; xlim([-1.6 1.6]); ylim([-1.6 1.6]);

subplot(1,2,2);
semilogy(EbN0, ber_th, 'Color',[0.04 0.18 0.35], 'LineWidth',1.8); hold on;
semilogy(EbN0, ber, 'o', 'Color',[0 0.54 0.54], ...
         'MarkerFaceColor',[0 0.54 0.54], 'MarkerSize',8);
grid on; box on;
xlabel('Eb/N0 (dB)'); ylabel('误码率 BER');
title('BER 曲线：理论值 vs 蒙特卡洛实测');
legend('理论值 Q(\surd(2Eb/N0))','实测值（每点 40 万符号）','Location','southwest');
ylim([1e-6 1]);

%% ---------------- 4. 结果打印与导出
fprintf('Eb/N0(dB): %s\n', sprintf('%8.0f', EbN0));
fprintf('理论 BER : %s\n', sprintf('%8.2e', ber_th));
fprintf('实测 BER : %s\n', sprintf('%8.2e', ber));

% 导出图片（可直接放进 PPT / 报告）
print(gcf, '-dpng', '-r200', '链路仿真_MATLAB.png');
disp('已导出 链路仿真_MATLAB.png —— 这张图就是你的，直接替换我给的示意图即可。');
