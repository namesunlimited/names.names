import random, itertools
def combo(first, second, joiner, cap2, n, seed):
    out = []
    for a, b in itertools.product(first, second):
        if a.lower() == b.lower(): continue
        out.append(a + joiner + (b.capitalize() if cap2 else b.lower()))
    random.Random(seed).shuffle(out)
    return out[:n]
def china(male):
    if male:
        a = "Zhi Jun Hao Yu Jia Wei Ming Zi Yi Xin Kai Jian Tian Bo Cheng Rui Yang Zhen Chen Xiao Hong Guo Wen Long Peng".split()
        b = "wei jie hao ming xuan yang ran yu jun kai cheng bo han lin feng tao xiang hui zhe peng long yi qiang yuan kang liang".split()
    else:
        a = "Xin Yu Jia Mei Li Ya Hui Shu Zi Yi Meng Rui Xiao Jing Wen Ying Qian Yan Lan Fang Min Hong Xue Ling Si Yun Shan Tian".split()
        b = "yi ting xuan ling jing yun hui yu xin min fei xue yao qi wen rong ni han lan mei hua shan yan zhen".split()
    return combo(a, b, "", False, 420, 11 if male else 12)
def korea(male):
    if male:
        a = "Min Seo Ji Hyun Joon Do Ye Ha Tae Sung Dong Jae Woo Seung Young Jun Sang Jin Yoon Eun Si Gun Kang Hyung Ju Su".split()
        b = "jun hyun ho woo min seok hoon jin sung yong kyu soo hwan hyuk chan wan bin gyu joon jae won il jung kyung beom".split()
    else:
        a = "Seo Ji Min Ha Yu Su Ye Eun Chae So Da Hye Soo Yoon Na Bo Seul Hae Jung Yeon Ga Hee Mi Sun".split()
        b = "yeon yoon ah min woo eun jin seo hee young ji bin rin na ra mi kyung hyun sun won joo ae ran".split()
    return combo(a, b, "-", False, 420, 21 if male else 22)
def taiwan(male):
    if male:
        a = "Chia Chih Chun Cheng Chien Guan Hao Hsiang Jun Kai Ming Po Shih Tsung Wei Yu Yi Zhi Jian Jia".split()
        b = "Hao Ming Wei Hung Chieh Han Cheng Hsiang Jie Jun Kai Lun Yuan Xuan Ting Yu Chen Yen".split()
    else:
        a = "Chia Hsin Hui Mei Pei Shu Szu Tzu Wan Ya Yi Yu Ching Li Jing".split()
        b = "Hui Ling Ting Yu Wen Chen Fen Ju Yi Yun Han Ying Jung Chi Min Ni Ping Hsuan Chun Jun".split()
    return combo(a, b, "-", True, 380, 31 if male else 32)
def vietnam(male):
    if male:
        a = "Minh Gia Quoc Thanh Duc Hoang Anh Bao Khanh Trung Huu Tuan Hai Quang Nhat Thien Xuan Dinh Manh".split()
        b = "Quan Bao Khang Huy Tuan Hung Long Nam Phuc Son Tai Thinh Tung Vinh Duy Hieu Kiet Lam Phong Quang Trung Dat Dung Khoa Nghia Nhan Thang Toan Binh Cuong".split()
    else:
        a = "Ngoc Thu Bao Minh Khanh Thuy Phuong Mai Kim Quynh Thanh Hoai Tuyet Diem Bich Thao Yen Hong".split()
        b = "Anh Linh Ngan Nhi Vy Han Trang Chau Huong Lan Mai My Tram Uyen Yen Hoa Phuong Thao Trinh Quyen Nga Hanh Giang Lien Oanh Nhung".split()
    return combo(a, b, " ", True, 400, 41 if male else 42)
def thailand(male):
    if male:
        a = "Teera Thana Kitti Natta Jira Sura Wara Wira Pana Chata Pratya Sitta Anu Anan Phum Worra Yutta Wicha".split()
        b = "pong wat sak chai pol phon rit sit wut korn".split()
    else:
        a = "Siri Supa Wipa Napa Wara Jira Sasi Pran Chan Duang Pha Kanya Nari Rattana Pimm".split()
        b = "porn wan rat nee ya tip sri wadee dao".split()
    return combo(a, b, "", False, 300, 51 if male else 52)
def singapore_cn(male):   # two-syllable pinyin given names written with a space
    if male: a, b = "Wei Jun Zhi Kai Yong Jia Ming Yi Zi Cheng Hong Yu".split(), "Jie Hao Wei Xiang Jun Kai Wen Yang Han Xuan Liang Ming".split()
    else: a, b = "Hui Mei Xiao Jia Li Pei Shu Wan Yan Yi Yu Zhi Jing Min Rui".split(), "Ling Min Ying Hui Shan Ting Yi Xin Wen Qi Xuan Yun".split()
    return combo(a, b, " ", True, 160, 61 if male else 62)
