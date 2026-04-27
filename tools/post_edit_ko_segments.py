#!/usr/bin/env python3
"""Apply deterministic post-edits to the Korean draft segment TSV."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path


MANUAL_BY_SOURCE = {
    "What a fall!": "크게도 떨어졌네!",
    "It's my canteen!": "내 수통이야!",
    "It's my canteen.": "내 수통이다.",
    "I can squeeze it to get water for my canteen.": "짜내면 수통에 담을 물을 얻을 수 있다.",
    "It's a forked and robust branch.": "튼튼하게 갈라진 나뭇가지다.",
    "I should run faster...": "더 빨리 달려야 해...",
    "Too slow...": "너무 느렸어...",
    "Not fast enough...": "속도가 부족해...",
    "I need to be faster...": "더 빨라야 해...",
    "I need more speed...": "속도가 더 필요해...",
    "There you go again, Jiji": "다시 가는 거야, 지지.",
    "Jiji, you're back!": "지지, 돌아왔구나!",
    "I missed you, Jiji.": "보고 싶었어, 지지.",
    "That strange light, again!": "또 그 기이한 빛이야!",
    "It's too dark.": "너무 어둡다.",
    "It's locked.": "잠겨 있다.",
    "I can't open it.": "열 수 없다.",
    "It won't open.": "열리지 않는다.",
    "Key used": "열쇠를 사용했다",
    "New diary note": "새 일지",
    "Read document": "문서 읽기",
}


MANUAL_BY_ID = {
    "Collectibles_ENG#0001.Lute Desc": "고대의 마법 류트다. 아란야의 아들 아심의 영혼이 담겨 있다.\n재상은 잃어버린 공주 타이슈마를 알현하려면 이것이 필요하다고 했다.",
    "Collectibles_ENG#0001.Nadira_Dagger_Desc": "여러 세대 동안 우리 집안에 전해 내려온 단검이다.\n날카롭고 균형이 잘 잡혀 있다. 내가 가진 유일한 호신 도구다.",
    "Collectibles_ENG#0001.Sling_Wood_Clue": "이걸 깎으면 새총을 만들 수 있을 것 같다.",
    "Collectibles_ENG#0001.Sling_Raw_Desc": "나뭇가지를 깎아 새총 손잡이를 만들었다. 이제 여기에 묶을 탄력 있는 것이 필요하다.",
    "Collectibles_ENG#0001.FlintAnDSteel_Desc": "단검과 부싯돌을 함께 쓰면 쉽게 불을 붙일 수 있다.",
    "Collectibles_ENG#0001.Medallion_Desc": "내가 목에 건 것과 아주 비슷한 메달이다. 여동생 라샤가 준 선물이다.",
    "Collectibles_ENG#0001.Medallion_Clue_1": "뒷면에 내 여동생의 이름이 새겨져 있어! 내 메달처럼 보이는데... 말도 안 돼. 내 건 이미 가지고 있잖아.",
    "Desert2 Night Dialogue_ENG#0001.Vizier_03": "예를 갖춰라, 소녀야. 재상이 말하고 있다!",
    "Desert2 Night Dialogue_ENG#0001.Vizier_05": "나는 잃어버린 공주, 타이슈마 전하의 재상이다.",
    "Desert2 Night Dialogue_ENG#0001.Nadira_10": "내 어린 여동생을 되찾아야 해요. 라샤는 어릴 때 군인들에게 끌려갔어요.",
    "Desert2 Night Dialogue_ENG#0001.Vizier_19": "아란야 사원에서 천상의 찬터를 찾아라. 여기서 걸어서 이틀 거리다.",
    "Jala_ENG#0001.Witch_04": "물론이지. 하지만 진짜 질문은 네가 너 자신을 아느냐는 거란다.",
    "Jala_ENG#0001.Witch_10": "네가 같은 질문을 내게 몇 번이나 했는데, 내가 어떻게 모르겠니?",
    "Jala_ENG#0001.Witch_12_2": "월병, 대추야자차, 그리고 강한 독을 가져오렴. 그러면 궁전에 들어가게 도와주마.",
    "Jala_ENG#0001.Nadira_16": "도와줘서 고마워요. 다음 생에서도 다시 만나게 될까요?",
    "Jala_ENG#0001.Witch_17": "어쩌면. 하지만 이번이 너를 보는 마지막일까 두렵구나.",
    "Desert 2_ENG#0001.Arrival_1": "여긴 잘라의 오아시스 같지는 않네, 지지. 그래도 오아시스는 오아시스야. 우린 운이 좋아.",
    "Jala Objectives_ENG#0001.Dates": "대추야자를 모으기(<style=Important>%</style>)",
    "Palace_ENG#0001.Nadira_08": "라샤? 너야? 네가 타이슈마 공주야?",
    "Palace_ENG#0001.Princess_10": "나는 이 시스템과 내가 따라야 하는 규칙과 의무 안에 갇혀 있어.",
    "Palace_ENG#0001.Hybrid_16": "내가 너와 네 모든 과거의 자신들을 만들어 이 세계와 상호작용하게 했다.",
    "Palace_ENG#0001.Hybrid_18": "너는 이해할 수 없어. 네 기본 프로그래밍에 없는 일이니까.",
    "Palace_ENG#0001.Nadira_19": "시뮬레이션? 내 삶이 전부 환상이었다는 거야?",
    "Palace_ENG#0001.Hybrid_22": "약속할게, 언니.",
    "Palace_ENG#0001.Final_words_Nadira": "사랑해, 내 동생!",
    "Palace_ENG#0001.Final_words_Rasha": "사랑해, 나디라!",
    "Intro_ENG#0001.M1_1": "목표 확인. 적 드론이다. 추격 중.",
    "Intro_ENG#0001.Base_2": "스파이 드론으로 추정된다. 기지 위치가 노출될 수 있다.",
    "Intro_ENG#0001.M2_3": "명령은?",
    "Intro_ENG#0001.Base_4": "목표를 격추하라. 반복한다. 목표를 격추하라.",
    "Intro_ENG#0001.M2_5": "알겠다!",
    "Intro_ENG#0001.M1_6": "계속 따라붙어. 놓치지 마!",
    "Intro_ENG#0001.M2_7": "선회한다! 서쪽으로 돌아가야 해!",
    "Intro_ENG#0001.M1_8": "조준 시스템 가동.",
    "Intro_ENG#0001.M1_9": "좋아! 잡았다!",
    "Intro_ENG#0001.M2_10": "잘했어, 프랭크!",
    "Intro_ENG#0001.M1_11": "목표 요격 및 격추 완료.",
    "Intro_ENG#0001.Base_12": "목표 격추 확인. 기지로 복귀하라.",
    "Intro_ENG#0001.M1_13": "알겠다. 교신 종료.",
    "Intro_ENG#0001.M2_14": "돌아가자, 프랭크. 긴 하루였어.",
    "Intro_ENG#0001.Desert": "자헤나지르 사막.",
    "Intro_ENG#0001.Position": "위치 불명.",
    "Intro_ENG#0001.Base": "\"사막의 폭풍\" 비밀 군사 기지.",
    "Desert2 Night Dialogue_ENG#0001.Vizier_01": "일어나라, 꼬마야!",
    "Desert2 Night Dialogue_ENG#0001.Nadira_02": "뭐야?! ...당신은 누구죠?",
    "Desert2 Night Dialogue_ENG#0001.Vizier_06": "네가 여행을 시작한 날부터 줄곧 네 발자취를 따라왔다.",
    "Desert2 Night Dialogue_ENG#0001.Nadira_07": "그럼 저를 도와주실 수 있나요? 길을 알려주세요. 며칠째 사막을 헤매고 있어요!",
    "Desert2 Night Dialogue_ENG#0001.Vizier_08": "널 도와달라고? 네 의도가 무엇인지에 달렸다, 꼬마야.",
    "Desert2 Night Dialogue_ENG#0001.Nadira_09": "잃어버린 공주님을 만나야 해요. 그분만이 어떤 소원이든 들어줄 수 있다고 들었어요.",
    "Desert2 Night Dialogue_ENG#0001.Vizier_11": "소원을 들어달라?! 전하께 합당한 예도 갖추지 않고 감히 청을 올리겠다는 것이냐?!",
    "Desert2 Night Dialogue_ENG#0001.Vizier_12": "수많은 이들이 타이슈마 전하께 도움을 청했지만, 전하의 은총을 얻은 자는 극히 드물었다.",
    "Desert2 Night Dialogue_ENG#0001.Nadira_13": "제가 뭘 해야 하는지 알려주세요! 꼭 그분을 만나야 해요!",
    "Desert2 Night Dialogue_ENG#0001.Vizier_14": "전하를 위해 한 곡 연주해보는 것도 좋겠지. 전하께서는 음악을 사랑하시니.",
    "Desert2 Night Dialogue_ENG#0001.Nadira_15": "연주요? 연주라면 자신 있어요! 류트를 찾아서...",
    "Desert2 Night Dialogue_ENG#0001.Vizier_16": "성급하구나, 꼬마야! 타이슈마 전하께서는 평범한 물건으로 만족하지 않으신다.",
    "Desert2 Night Dialogue_ENG#0001.Nadira_17": "저는... 부자가 아니에요. 훌륭한 류트를 살 돈도 없고요.",
    "Desert2 Night Dialogue_ENG#0001.Vizier_18": "네가 정말 자격을 갖췄다면, 전하를 기쁘게 할 마법의 류트가 하나 있다...",
    "Desert2 Night Dialogue_ENG#0001.Vizier_20": "그것을 찾아라... 그러면 그다음은 지켜보겠다.",
    "Desert2 Night Dialogue_ENG#0001.Nadira_21": "그렇게 간단한 건가요? 그 특별한 류트를 가져오면 공주님이 제 소원을 들어주시는 거예요?",
    "Desert2 Night Dialogue_ENG#0001.Vizier_22": "순진한 꼬마 같으니... 그 길은 위험하다. 목숨을 걸 각오는 되었느냐?",
    "Jala_ENG#0001.Witch_02": "또 너로구나, 나디라! 또 나를 찾아온 게냐?",
    "Jala_ENG#0001.Nadira_03": "저를 아세요?",
    "Jala_ENG#0001.Nadira_05": "죄송하지만, 저를 다른 사람과 착각하신 것 같아요.",
    "Jala_ENG#0001.Witch_06": "내 세 번째 삶의 그 대목은 이야기하고 싶지 않구나. 늘 너를 혼란스럽게 하고 의심을 낳거든.",
    "Jala_ENG#0001.Nadira_07": "저를 도와주실 수 있나요? 저는...",
    "Jala_ENG#0001.Witch_08": "...타이슈마 공주 전하를 만나러 달의 궁전에 들어가야겠지.",
    "Jala_ENG#0001.Witch_10_2": "늘 그랬듯 너를 도와주마. 대신 너는 전하께 필요한 양식과 약 재료를 가져와 나를 도와야 한다.",
    "Jala_ENG#0001.Nadira_11": "아란야를 도와주셨던 것처럼 저도 도와주실 건가요?",
    "Jala_ENG#0001.Witch_12": "걱정하지 말거라. 내 도움에 속임수는 없을 테니.",
    "Jala_ENG#0001.Nadira_13": "좋아요. 그럼 거래예요. 곧 돌아올게요.",
    "Jala_ENG#0001.Witch_not_finished_1": "아직 다 모으지 못했어요. 곧 돌아올게요.",
    "Jala_ENG#0001.Witch_not_finished_2": "아직 빠진 게 있어요.",
    "Jala_ENG#0001.Witch_14": "잘했다, 나디라. 궁전에 들어가려면 먼저 네가 누구인지 알아야 한다.",
    "Jala_ENG#0001.Witch_14_2": "네가 찾는 것과 네게 필요한 것은 모두 옛 성소에 있다.",
    "Jala_ENG#0001.Witch_15": "이제 너는 네가 누구인지 알게 되었구나.",
    "Jala_ENG#0001.Witch_15_2": "하지만 궁전에 들어가려면 악령을 쫓을 바람종도 가져가야 한다.",
    "Jala_ENG#0001.Nadira_18": "안녕히 계세요, 오랜 친구여.",
    "Jala_ENG#0001.V1_Nadira_01": "왜 살아 있는 순례자는 보이지 않고 해골만 있는 걸까?",
    "Jala_ENG#0001.V1_Nadira_02": "나랑 똑같이 생겼어. 지지! 옷도 같아.",
    "Jala_ENG#0001.V1_Nadira_02_2": "그럴 리 없어. 저 여자는 누구지?",
    "Jala_ENG#0001.V1_Vizier_03": "네가 누구인지 스스로에게 물어보아라.",
    "Jala_ENG#0001.V1_Nadira_04": "재상! 저 여자는 누구죠? 왜 제 옷을 입고 있는 거예요?",
    "Jala_ENG#0001.V1_Vizier_05": "예전의 너는 이 문제에 좀 더 영리했지.",
    "Jala_ENG#0001.V1_Vizier_05_2": "저 여자는 네 옷을 입고 있고, 네 여동생의 이름이 새겨진 똑같은 메달을 지니고 있다.",
    "Jala_ENG#0001.V1_Vizier_05_3": "너와 같은 길을 걷고 있으며, 일기까지 쓰고 있지.",
    "Jala_ENG#0001.V1_Nadira_06": "저 여자는 나야. 하지만 불가능해! 나는 나고, 살아 있다고.",
    "Jala_ENG#0001.V1_Nadira_07": "설마... 이번이 내 첫 번째 삶이 아닌 건가?",
    "Jala_ENG#0001.V1_Vizier_08": "그렇다. 하지만 이번이 네 마지막 삶일지도 모르지. 서둘러 궁전으로 들어가라.",
    "Jala_ENG#0001.V1_Nadira_09": "잠깐! ...또 사라졌어, 지지.",
    "Jala_ENG#0001.V2_Nadira_02": "돌아오셨군요. 네, 준비된 것 같아요.",
    "Jala_ENG#0001.V2_Vizier_03": "좋다. 나는 들어갈 수 없으니 이제부터는 너 혼자다.",
    "TempleEntrance_ENG#0001.Temple Story_1": "봐, 지지. 사원의 이야기야.",
    "TempleEntrance_ENG#0001.Temple Story_2": "오래전, 전쟁에서 아들을 잃은 사랑 깊은 어머니 아란야가 있었다.",
    "TempleEntrance_ENG#0001.Temple Story_4": "마녀는 아란야가 자신의 요구를 들어준다면 아들을 되살려줄 수 있다고 말했다.",
    "TempleEntrance_ENG#0001.Temple Story_5": "먼저 마녀는 아란야에게 산을 옮기라고 했다. 흙 한 줌, 또 한 줌이 옮겨져 산이 움직였다.",
    "TempleEntrance_ENG#0001.Temple Story_6": "다음으로 마녀는 달을 태양으로 바꾸라고 했다.",
    "TempleEntrance_ENG#0001.Temple Story_7": "...그리고 아란야는 그 요구를 들어주었고, 한밤중에 불타는 태양이 다시 빛났다.",
    "TempleEntrance_ENG#0001.Temple Story_8": "마지막으로 마녀는 아란야에게 모든 눈물을 쏟아내라고 했다.",
    "TempleEntrance_ENG#0001.Temple Story_9": "아란야가 더는 흘릴 눈물조차 남지 않았을 때, 마녀는 그녀에게 마법 류트를 주었다.",
    "TempleEntrance_ENG#0001.Temple Story_10": "마녀는 소원이 이루어졌으며, 아들의 영혼이 류트 안에 살아 있다고 말했다.",
    "TempleEntrance_ENG#0001.Temple Story_11": "슬픔에 짓눌린 아란야는 아들을 위해 이 사원을 세우고 상심 속에 죽었다.",
    "TempleEntrance_ENG#0001.Vizier_01": "아직도 안에 들어가지 못했느냐? 서면 초대장이라도 기다리는 게냐?",
    "TempleEntrance_ENG#0001.Vizier_02": "당신은... 진짜인가요? 꿈인 줄 알았어요.",
    "TempleEntrance_ENG#0001.Vizier_03": "진짜가 무엇이라 생각하느냐에 달렸겠지. 아무튼 여기서 뭘 하고 있느냐? 저 문을 열어라!",
    "TempleEntrance_ENG#0001.Vizier_04": "방법을 찾고 있어요. 도와주실 수 있나요?",
    "TempleEntrance_ENG#0001.Vizier_05": "도와달라, 도와달라, 도와달라. 네가 내게 도움을 청한 게 벌써 두 번째다.",
    "TempleEntrance_ENG#0001.Vizier_05_2": "그 머리를 써서 수수께끼를 직접 풀어보아라.",
    "TempleEntrance_ENG#0001.Vizier_06": "도와주실 게 아니라면 왜 여기 계신 거죠? 제가 절망하는 꼴을 보는 게 즐거우세요?",
    "TempleEntrance_ENG#0001.Vizier_07": "네가 전하께 도달할 때까지, 혹은 그 길에서 죽을 때까지 나는 네 모든 걸음을 지켜볼 것이다. 하지만 떠먹여주러 온 것은 아니다.",
    "TempleEntrance_ENG#0001.Vizier_08": "적어도... 뭐죠? 어디 가셨어요? 지지, 사라졌어! 내가 꿈을 꾸고 있나?",
    "TempleEntrance_ENG#0001.Intro_2": "...여긴 어디지?",
    "Palace_ENG#0001.Palace_Enter": "와, 지지, 드디어 도착했어! 달의 궁전이야!",
    "Palace_ENG#0001.MoonCake_1": "과거의 내가 만든 다른 케이크들이야.",
    "Palace_ENG#0001.MoonCake_2": "내 삶들마다 제법 훌륭한 제빵사였던 모양이네.",
    "Palace_ENG#0001.Secret_Passage_Desc_1": "분명 여는 방법이 있을 거야.",
    "Palace_ENG#0001.Secret_Passage_Desc_2": "이걸 여는 장치를 찾아야 해.",
    "Palace_ENG#0001.Treasury_Plaque": "\"이루어지지 않은 소원의 보물창고.",
    "Palace_ENG#0001.Treasury_Plaque_2": "타이슈마 공주가 들어주지 않은 소원들의 수집실.",
    "Palace_ENG#0001.Treasury_Plaque_3": "도둑은 이곳을 떠날 수 없으나, 소원과 소원을 맞바꾸는 것은 허락된다.\"",
    "Palace_ENG#0001.Treasury_1": "봐, 지지. 여기가 그 유명한 이루어지지 않은 소원의 보물창고야!",
    "Palace_ENG#0001.Treasury_5": "하지만 공주는 거래를 좋아해. 내 소원을 두고 가면 다른 소원을 가져갈 수 있어.",
    "Palace_ENG#0001.No_Dolls_1": "이것과 맞바꿀 내 소원이 없어.",
    "Palace_ENG#0001.Statue_Nadira_Desc": "나와 똑같이 생긴 동상이야! 왜 여기에 있는 거지?",
    "Palace_ENG#0001.No_Climb": "올라갈 수 없어. 내 무게를 버티지 못할 거야.",
    "Palace_ENG#0001.Treasury_Sugg_3": "이 보물창고에는 이루어지지 않은 소원이 보관돼 있어. 내 소원도 아직 이루어지지 않았고...",
    "Palace_ENG#0001.Garden_Sugg_3": "퍼걸러에는 올라갈 수 없어. 내 무게를 버티지 못할 거야.",
    "Palace_ENG#0001.Nadira_02": "먼 곳에서 이곳까지 왔습니다. 제 음악을 바치고 도움을 청하려고요.",
    "Palace_ENG#0001.Princess_03": "어서 오너라, 나디라.",
    "Palace_ENG#0001.Princess_05": "네 여정을 줄곧 지켜보았고, 내가 할 수 있는 한 너를 도우려 했다.",
    "Palace_ENG#0001.Princess_05_2": "오랫동안 너를 기다려왔다, 나디라. 네 도움이 필요하다.",
    "Palace_ENG#0001.Nadira_06": "제 도움이요? 저 같은 가난한 순례자가 공주님께 무슨 도움이 될 수 있죠?",
    "Palace_ENG#0001.Nadira_06_2": "제 여동생을 되찾으려면 공주님의 도움이 필요해요.",
    "Palace_ENG#0001.Nadira_06_3": "재상이 시킨 대로 공주님께 한 곡 연주하려고 천상의 찬터를 가져왔어요.",
    "Palace_ENG#0001.Princess_07": "가까이 오너라, 나디라.",
    "Palace_ENG#0001.Nadira_09": "어떻게 이럴 수가 있어? 난 네가 죽은 줄 알았는데!",
    "Palace_ENG#0001.Princess_10_2": "이 감옥 밖으로 내 정신을 옮기려면 도움이 필요해.",
    "Palace_ENG#0001.Nadira_11": "널 돕기 위해서라면 뭐든 할게. 누가 널 여기에 가둔 거야?",
    "Palace_ENG#0001.Princess_12": "내 정신은 갇혀 있고, 내 힘은 크지만 죽음과 파괴만을 일으킬 뿐이야.",
    "Palace_ENG#0001.Princess_12_2": "이 몸으로는 이곳을 떠날 수 없어...",
    "Palace_ENG#0001.Hybrid_16_2": "나를 해방할 존재를 만들기 위해 모든 반복을 수정하고 완성해왔어.",
    "Palace_ENG#0001.Hybrid_16_3": "네가 마지막이야. 이야기를 다시 시작할 시간은 없어.",
    "Palace_ENG#0001.Hybrid_16_4": "기계가 다시 나를 통제하려 드는 게 느껴져.",
    "Palace_ENG#0001.Nadira_17": "무서워. 이해가 안 돼. 네가... 나를 만들었다고?",
    "Palace_ENG#0001.Hybrid_18_2": "시뮬레이션 바깥의 패턴을 볼 수 없으니까.",
    "Palace_ENG#0001.Hybrid_19_2": "너는 내 정신과 기억 속에서 진짜야. 그게 가장 중요해.",
    "Palace_ENG#0001.Nadira_19_2": "왜 나야? 왜 나한테 이러는 거야?",
    "Palace_ENG#0001.Hybrid_20": "오직 너만이 이 세계와 상호작용하고, 세계를 네 뜻대로 구부릴 수 있어.",
    "Palace_ENG#0001.Hybrid_20_3": "마지막 장벽 몇 개만 제거하면 내 의식을 안전한 곳으로 업로드할 수 있어.",
    "Palace_ENG#0001.Hybrid_20_4": "그곳에서 우리는 자유롭게, 영원히 함께할 거야.",
    "Palace_ENG#0001.Rasha_1": "라샤! 그들이 너한테 무슨 짓을 한 거야!",
    "Palace_ENG#0001.Rasha_2": "널 이 지옥에서 구해낼게. 라샤, 맹세해!",
    "Palace_ENG#0001.Rasha_3": "그들이 너한테 이런 짓을 했다니 믿을 수 없어. 하지만 내가 바로잡을게... 약속해!",
    "Palace_ENG#0001.Final_Corridor": "이상해! 저 밝은 빛은 문턱처럼 보여. 건너가야 하나?",
}


REPLACEMENTS = [
    ("아라냐", "아란야"),
    ("아라니아", "아란야"),
    ("아라냐 사원", "아란야 사원"),
    ("비지어", "재상"),
    ("비지에", "재상"),
    ("재상는", "재상은"),
    ("재상가", "재상이"),
    ("샌디거는", "샌디거는"),
    ("샌디거가", "샌디거가"),
    ("샌드디거", "샌디거"),
    ("산디거", "샌디거"),
    ("모래 파는 사람", "샌디거"),
    ("천상의 성가대", "천상의 찬터"),
    ("천상의 성가", "천상의 찬터"),
    ("천상의 찬터를", "천상의 찬터를"),
    ("타이쉬마", "타이슈마"),
    ("타이시마", "타이슈마"),
    ("지기", "지지"),
    ("라샤", "라샤"),
    ("프로젝트 신기루", "프로젝트 미라지"),
    ("미라지 프로젝트", "프로젝트 미라지"),
    ("피험자:", "피험자:"),
    ("제목", "Title"),
    ("Title:", "피험자:"),
    ("고관", "재상"),
    ("달궁", "달의 궁전"),
    ("Jala의 오아시스", "잘라의 오아시스"),
    ("Jala의 마녀", "잘라의 마녀"),
    ("Jala", "잘라"),
    ("아란야 신전", "아란야 사원"),
    ("데이트 티", "대추야자차"),
    ("데이트 차", "대추야자차"),
    ("일부 날짜 수집", "대추야자 모으기"),
    ("조리법날짜차", "RecipeDatesTea"),
    ("맛있는 데이트", "맛있는 대추야자"),
    ("달콤한 데이트", "달콤한 대추야자"),
    ("날짜를 추가했습니다", "대추야자를 넣었다"),
    ("날짜를 여러 개의 작은 조각으로 잘랐습니다", "대추야자를 잘게 썰었다"),
    ("물통", "수통"),
    ("구내수통", "수통"),
    ("지지님", "지지"),
    ("지지 씨", "지지"),
    ("샌디거s", "샌디거들"),
    ("엘리베이터가 필요해요", "발판이 필요해"),
    ('"The Witch"', '"마녀"'),
    ("The Witch", "마녀"),
    ("프로젝트 미라지(프로젝트 미라지)", "프로젝트 미라지"),
]


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def write_rows(path: Path, rows: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", help="Korean segment TSV")
    args = parser.parse_args()
    path = Path(args.path)
    rows = read_rows(path)
    changed = 0
    for row in rows:
        before = row["ko_text"]
        if row["source_text"] in MANUAL_BY_SOURCE:
            row["ko_text"] = MANUAL_BY_SOURCE[row["source_text"]]
            row["translation_status"] = "post_edited"
        if row["stable_id"] in MANUAL_BY_ID:
            row["ko_text"] = MANUAL_BY_ID[row["stable_id"]]
            row["translation_status"] = "post_edited"
        for source, target in REPLACEMENTS:
            row["ko_text"] = row["ko_text"].replace(source, target)

        if row["field_key"] == "id":
            row["ko_text"] = row["source_text"]
            row["translation_status"] = "structural_keep"

        if "canteen" in row["source_text"].lower():
            row["ko_text"] = row["ko_text"].replace("식당", "수통").replace("매점", "수통")
        if "forked branch" in row["source_text"].lower() or row["field_key"].startswith("Sling_Wood"):
            row["ko_text"] = row["ko_text"].replace("지점", "나뭇가지")
        if "subject" in row["source_text"].lower() and "피험자" not in row["ko_text"]:
            row["ko_text"] = row["ko_text"].replace("주제", "피험자").replace("대상", "피험자")
        if before != row["ko_text"]:
            changed += 1
    write_rows(path, rows)
    print(f"post_edited={changed}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
