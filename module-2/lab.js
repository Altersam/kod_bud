// Each model returns the successive states of one classroom experiment.
(() => {
  "use strict";
  const section = document.querySelector("[data-lab]");
  if (!section) return;
  const mount = section.querySelector(".lab-content");
  if (!mount) return;

  function power(base, exponent, mod) {
    let value = 1;
    for (let i = 0; i < exponent; i++) value = value * base % mod;
    return value;
  }
  const step = (title, text, view) => ({title, text, view});
  const flow = (nodes, current, reject = false) => ({type:"flow", nodes, current, reject});
  const tiles = (values, active, unit) => ({type:"tiles", values, active, unit});
  const bars = (values, max) => ({type:"bars", values, max});
  const ring = (count, current) => ({type:"ring", count, current});
  const presets = (label, values) => ({label, values});
  const range = (label, min, max, initial) => ({label, min, max, initial});

  const labs = {
    15: {
      title:"Остаток на циферблате", prompt:"Начните с отметки 10. Где окажется стрелка через несколько часов?",
      control:range("Прибавить часов", 1, 16, 5),
      run(hours) {
        return Array.from({length:hours + 1}, (_, i) => {
          const value = (10 + i) % 12;
          return step(i ? "10 + " + i + " ≡ " + value + " (mod 12)" : "Старт на отметке 10",
            i === 2 ? "После отметки 11 стрелка вернулась к нулю. Числа 12 и 0 дают одинаковый остаток по модулю 12." :
            i === hours ? "Целая сумма равна " + (10+i) + ". После деления на 12 остаётся " + value + "." :
            "Каждый следующий час сдвигает стрелку на одну позицию по часовой стрелке.", ring(12, value));
        });
      }
    },
    16: {
      title:"Как уменьшаются числа в алгоритме Евклида", prompt:"Смените пару и проследите, какой остаток последним окажется ненулевым.",
      control:presets("Пара чисел", ["48 и 18","25 и 14","24 и 18"]),
      run(i) {
        let [a,b] = [[48,18],[25,14],[24,18]][i];
        const max = a, frames = [];
        while (b) {
          const r = a % b;
          frames.push(step(a + " = " + Math.floor(a/b) + " × " + b + " + " + r,
            "В следующем делении делитель станет делимым, а остаток — новым делителем.",
            bars([["Делимое",a],["Делитель",b],["Остаток",r]], max)));
          [a,b] = [b,r];
        }
        frames.push(step("НОД = " + a, a === 1 ? "Общий делитель равен единице. Числа взаимно просты." :
          "Оба исходных числа делятся на " + a + ". Пара не взаимно проста.", bars([["Последний делитель",a],["Остаток",0]],max)));
        return frames;
      }
    },
    17: {
      title:"Степень из двоичных разрядов", prompt:"Измените показатель. Какие квадраты тройки понадобятся для вычисления остатка по модулю 17?",
      control:range("Показатель степени",1,15,13),
      run(e) {
        const bits = [1,2,4,8].filter(n => n <= e);
        const blocks = bits.map(n => ["3^" + n, String(power(3,n,17))]);
        const frames = [step(e + " = " + bits.filter(n => n & e).join(" + "),
          "Остатки для степеней 1, 2, 4, 8 получают последовательным возведением в квадрат.", tiles(blocks,[],"Степень и её остаток"))];
        let acc = 1;
        const used = [];
        bits.forEach((bit,j) => {
          const prev = acc, selected = Boolean(e & bit);
          if (selected) { acc = acc * power(3,bit,17) % 17; used.push(j); }
          frames.push(step(selected ? prev+" × "+power(3,bit,17)+" mod 17 = "+acc : "Разряд "+bit+" пропускаем",
            "После разбора разряда " + bit + " накопленный остаток равен " + acc + ".",
            tiles(blocks,[...used],"Выбранные множители")));
        });
        return frames;
      }
    },
    18: {
      title:"Делитель на границе корня", prompt:"Проверьте 49 и соседнее простое число. Когда алгоритм может остановиться?",
      control:presets("Проверяемое число",["49","47","51","1"]),
      run(i) {
        const n=[49,47,51,1][i], bound=Math.floor(Math.sqrt(n));
        if(n===1) return [step("Начинаем с определения","У простого числа ровно два положительных делителя.",tiles([["Делитель","1"]],[],"Делители единицы")),
          step("1 не является простым","У единицы один положительный делитель.",tiles([["Делитель","1"]],[0],"Единственный делитель"))];
        const ds=Array.from({length:bound-1},(_,j)=>j+2), cells=ds.map(d=>["Делитель",String(d)]);
        const frames=[step("Проверяем до "+bound+" включительно","У составного числа есть множитель, который не превышает его квадратного корня.",tiles(cells,[],"Кандидаты"))];
        for(const [j,d] of ds.entries()){
          const r=n%d;
          frames.push(step(n+" mod "+d+" = "+r,r ? "Переходим к следующему делителю." : "Найдено разложение: "+n+" = "+d+" × "+(n/d)+". Число составное.",tiles(cells,[j],"Проверяемый делитель")));
          if(!r)return frames;
        }
        frames.push(step(n+" — простое число","Все остатки ненулевые. Проверены все кандидаты вплоть до целой части корня.",tiles(cells,ds.map((_,j)=>j),"Проверенные делители")));
        return frames;
      }
    },
    19: {
      title:"Сборка пары RSA",prompt:"Выберите два простых числа и проследите, как из них получаются открытый и закрытый показатели.",
      control:presets("Простые множители",["5 и 11","7 и 13","11 и 17"]),
      run(i){
        const [p,q,e]=[[5,11,3],[7,13,5],[11,17,3]][i],n=p*q,phi=(p-1)*(q-1);
        let d=1;while(e*d%phi!==1)d++;
        const nodes=[["Множители",p+" × "+q],["Модуль","n = "+n],["Функция Эйлера","φ = "+phi],["Показатели","e = "+e+", d = "+d]];
        return [step("Берём различные простые числа","Малые числа позволяют проверить весь пример вручную.",flow(nodes,0)),
          step("n = "+p+" × "+q+" = "+n,"Модуль входит в открытый ключ.",flow(nodes,1)),
          step("φ(n) = "+(p-1)+" × "+(q-1)+" = "+phi,"Выбираем e = "+e+" так, чтобы НОД(e, φ) = 1.",flow(nodes,2)),
          step("Проверка: "+e+" × "+d+" mod "+phi+" = 1","Открытый ключ — ("+n+", "+e+"). Закрытый показатель в учебном примере равен "+d+".",flow(nodes,3))];
      }
    },
    20: {
      title:"Сообщение проходит через RSA",prompt:"При n = 55 и e = 3 проверьте, как выбор закрытого показателя влияет на возврат сообщения 9.",
      control:presets("Закрытый показатель",["d = 27","d = 5","d = 3"]),
      run(i) {
        const d=[27,5,3][i],c=power(9,3,55),out=power(c,d,55);
        const nodes=[["Ввод","m = 9"],["Шифртекст","c = "+c],["Расшифровано","m′ = "+out]];
        return [step("Сообщение входит в диапазон","9 лежит между 0 и 54 включительно.",flow(nodes,0)),step("9³ mod 55 = "+c,"Зашифрованное число передаётся на следующую операцию.",flow(nodes,1)),
          step(c+"^"+d+" mod 55 = "+out,out===9?"Исходное значение восстановлено. В этой паре 3d ≡ 1 (mod 40).":"Получено другое число. Выбранный показатель не обратен 3 по модулю 40.",flow(nodes,2,out!==9))];
      }
    },
    21: {
      title:"Укладка сообщения в блоки AES",prompt:"Поменяйте длину сообщения с 16 на 17 байтов. Сколько блоков теперь потребуется для размещения данных?",
      control:range("Длина в байтах",1,48,17),
      run(n){
        const count=Math.ceil(n/16), frames=[];
        for(let i=0;i<=count;i++){
          const filled=Math.min(i*16,n);
          frames.push(step(i?"Размещено "+filled+" из "+n+" байтов":"Размер блока — 16 байтов",
            i===count?"Данные занимают "+count+" бл. Свободные позиции показаны точками. Расширение при шифровании зависит от режима и дополнения.":
            "Одна клетка соответствует байту. На следующем шаге заполняется очередной блок.",
            {type:"bytes",count,filled}));
        }
        return frames;
      }
    },
    22: {
      title:"Как принимается сообщение AES-GCM",prompt:"Измените одно условие и посмотрите, на какой проверке нужно остановиться.",
      control:presets("Сценарий",["Корректное сообщение","Подменённый тег","Повтор nonce при шифровании"]),
      run(i){
        const nodes=[["Отправитель","AES-GCM"],["Шифрование","Nonce"],["Получатель","Проверка тега"],["Приложение","Данные"]];
        const steps=[step("Выбран режим GCM","Режим обеспечивает шифрование и проверку целостности.",flow(nodes,0)),
          step(i===2?"Повтор nonce под тем же ключом":"Nonce уникален для этого ключа",i===2?"Отправитель должен предотвратить шифрование с повторным nonce. Эту проблему нельзя выявить одной проверкой тега у получателя.":"Отправитель передаёт nonce, шифртекст и тег.",flow(nodes,1,i===2))];
        if(i!==2)steps.push(step(i===1?"Проверка тега не прошла":"Тег подтверждён",i===1?"Получатель отклоняет сообщение. Данные не передаются приложению.":"Библиотека проверила тег для принятых данных.",flow(nodes,2,i===1)));
        if(!i)steps.push(step("Данные переданы приложению","Используем результат после успешной проверки.",flow(nodes,3)));
        return steps;
      }
    },
    23: {
      title:"Один байт меняет HMAC",prompt:"У отправителя и получателя общий учебный ключ demo-key. Сравните результат при доставке исходного и изменённого текста.",
      control:presets("Что получено",["score=10","score=11"]),
      run(i){
        const text=["score=10","score=11"][i],tag=["e636754db8652560","450cce023d30d144"][i];
        const nodes=[["Отправлено","score=10"],["Получено",text],["Локальный тег",tag.slice(0,8)+"…"]];
        return [step("Отправитель вычислил тег","Первые восемь байтов HMAC-SHA256: e636754db8652560. На практике сравнивают полный тег.",flow(nodes,0)),
          step("Получатель обрабатывает "+text,"Использованы байты ASCII и тот же ключ demo-key. Переданный тег остался исходным.",flow(nodes,1)),
          step(i?"Теги различаются":"Теги совпали","Первые восемь байтов пересчитанного тега: "+tag+". "+(i?"Сообщение отклоняется.":"Проверка целостности пройдена."),flow(nodes,2,Boolean(i)))];
      }
    },
    24: {
      title:"Пропускной пункт API",prompt:"У подлинного запроса может быть правильный тег даже при повторной доставке. Пройдите три проверки.",
      control:presets("Запрос",["Новый подлинный","Повтор того же ID","Старая метка времени","Неверный тег"]),
      run(i){
        const nodes=[["Проверка 1","HMAC"],["Проверка 2","Время"],["Проверка 3","ID запроса"],["Результат","Исполнение"]];
        const steps=[step("Запрос принят для проверки","Проверяются тег по подписанным полям, время и уникальность идентификатора.",flow(nodes,-1))];
        for(const [idx,pair] of [["HMAC",i!==3],["Время",i!==2],["ID",i!==1]].entries()){
          const [name,ok]=pair;
          steps.push(step(name+(ok?" — проверка пройдена":" — запрос отклонён"),ok?["Содержание аутентифицировано.","Запрос попал в допустимое окно времени.","Идентификатор ещё не использован."][idx]:["Тег не соответствует данным.","Истёк срок действия запроса.","Операция с этим идентификатором уже выполнялась."][idx],flow(nodes,idx,!ok)));
          if(!ok)return steps;
        }
        steps.push(step("Операция выполнена один раз","Идентификатор фиксируют атомарно с исполнением, чтобы два одновременных запроса не повторили действие.",flow(nodes,3)));
        return steps;
      }
    },
    25: {
      title:"Один пароль, две соли",prompt:"У двух учебных пользователей одинаковый пароль demo-password. Что будет видно при сравнении сохранённых записей?",
      control:presets("Соль второй записи",["Своя соль","Та же соль"]),
      run(i){
        const a="0eda8bce42e6b402", b=i?a:"48a70bcc76683dfb";
        const pair=(x,y)=>({type:"pair",values:[["Запись Алисы",x],["Запись Боба",y]]});
        return [step("Исходные данные совпадают","Две независимые регистрации используют одинаковый учебный пароль.",pair("demo-password","demo-password")),
          step(i?"Соль повторилась":"Соли различаются","Демонстрационные соли длиной 16 байтов. В приложении библиотека создаёт их случайно для каждой записи.",pair("a4 × 16",i?"a4 × 16":"b7 × 16")),
          step(i?"Результаты совпали":"Результаты различаются","Показаны первые восемь байтов PBKDF2-HMAC-SHA256 при 100 000 итераций. Число итераций здесь — параметр примера.",pair(a,b))];
      }
    },
    26: {
      title:"Решение о миграции записи",prompt:"Портал хранит версию политики. Проследите, что можно сделать при успешном входе пользователя.",
      control:presets("Запись",["Argon2id · текущий профиль","Argon2id · старый профиль","Устаревший SHA-256"]),
      run(i){
        const names=["Argon2id / v2","Argon2id / v1","SHA-256"],nodes=[["Вход","Пароль"],["Текущая запись",names[i]],["Решение",i?"Обновить":"Сохранить"]];
        return [step("Поступил пароль при входе","Пример рассматривает успешную проверку пароля. При ошибке вход отклоняют без обновления записи.",flow(nodes,0)),
          step("Читаем алгоритм и параметры",i===2?"Быстрая функция устарела для хранения паролей.":i===1?"Алгоритм подходит, но параметры ниже политики портала.":"Параметры соответствуют текущей политике.",flow(nodes,1)),
          step(i?"Пересчитать запись с новой солью":"Оставить текущую запись",i?"Используем введённый и проверенный пароль, создаём запись Argon2id по текущему профилю и атомарно заменяем старую.":"Повторное вычисление новой записи на этом входе не требуется.",flow(nodes,2))];
      }
    },
    27: {
      title:"Путь доверия к документу",prompt:"Проследите, как доверенный корень, сертификат автора и подпись участвуют в проверке документа.",
      control:presets("Состояние",["Всё действительно","Неизвестный корень","Сертификат отозван","Документ изменён"]),
      run(i){
        const nodes=[["Хранилище","Корневой УЦ"],["Цепочка","УЦ → автор"],["Проверка","Подпись"],["Итог","Доверие"]];
        const frames=[step("Начинаем с политики доверия","Пример предполагает разрешённое назначение ключа и действующие сроки.",flow(nodes,-1))];
        const good=["Корень заранее включён в доверенное хранилище.","Подписи цепочки проверены, статус и назначение сертификата автора допустимы.","Открытый ключ автора подтверждает подпись над полученными данными."];
        const bad=["Корневой сертификат не входит в доверенное хранилище.","Сертификат автора отозван.","Содержимое документа изменилось после подписания."];
        for(let j=0;j<3;j++){const fail=i===j+1;frames.push(step(fail?"Проверка остановлена":nodes[j][1]+" — принято",fail?bad[j]:good[j],flow(nodes,j,fail)));if(fail)return frames;}
        frames.push(step("Документ принят","И цепочка доверия, и проверка подписи удовлетворяют политике.",flow(nodes,3)));
        return frames;
      }
    },
    28: {
      title:"Две регистрации одновременно",prompt:"Оба пользователя записываются на портал в одно время. Проследите, какие имена остаются в хранилище.",
      control:presets("Способ записи",["JSON · чтение и полная перезапись","SQLite · отдельные транзакции"]),
      run(i){
        const view=(a,b,db)=>({type:"pair",values:[["Запрос Алисы",a],["Запрос Боба",b],["Хранилище",db]]});
        return [step("Исходное состояние пусто","Два независимых запроса приходят почти одновременно.",view("Ожидание","Ожидание","∅")),
          step(i?"Две вставки строк":"Оба прочитали пустой файл",i?"Каждый запрос вставляет только свою запись. Предполагаются разные уникальные логины.":"Каждый запрос готовит собственную полную копию JSON.",view(i?"INSERT Алиса":"[Алиса]",i?"INSERT Боб":"[Боб]","∅")),
          step("Запись Алисы завершена",i?"Транзакция Алисы зафиксирована. Вставка Боба может дождаться освобождения записи.":"Полная копия Алисы сохранена на диск.",view("Готово","Ожидание","Алиса")),
          step(i?"Сохранены два пользователя":"Запись Алисы потеряна",i?"После фиксации обеих транзакций доступны обе строки.":"Боб перезаписал файл своей устаревшей копией. Для файловой схемы требуется согласовать весь цикл чтения и записи.",view("Готово","Готово",i?"Алиса, Боб":"Боб"))];
      }
    }
  };
  // Only lesson-defined strings and bounded numeric values are rendered in diagrams.
  const lesson = labs[section.dataset.lab];
  if (!lesson) return;
  const control = lesson.control;
  const editor = control.values
    ? '<select id="lab-input">' + control.values.map((v,i)=>'<option value="'+i+'">'+v+'</option>').join("") + '</select>'
    : '<div class="lab-slider"><input id="lab-input" type="range" min="'+control.min+'" max="'+control.max+'" value="'+control.initial+'"><output for="lab-input"></output></div>';
  mount.innerHTML = '<div class="lab-panel"><div class="lab-intro"><h3>'+lesson.title+'</h3><p>'+lesson.prompt+'</p></div>'+
    '<div class="lab-controls"><label for="lab-input">'+control.label+'</label>'+editor+'</div>'+
    '<div class="lab-stage"></div><div class="lab-caption" aria-live="polite" aria-atomic="true"><strong></strong><p></p></div>'+
    '<div class="lab-transport"><button type="button" class="lab-play">▶ Воспроизвести</button>'+
    '<div class="lab-steps"><button type="button" class="lab-back" aria-label="Предыдущий шаг">←</button><span class="lab-count"></span><button type="button" class="lab-next" aria-label="Следующий шаг">→</button></div></div></div>';
  const get = selector => mount.querySelector(selector);
  const input=get("#lab-input"), stage=get(".lab-stage"), play=get(".lab-play"), back=get(".lab-back"), next=get(".lab-next");
  let frames=[], index=0, timer=null;

  function diagram(v, prior) {
    if(v.type==="ring") {
      const angle=v.current*360/v.count;
      let start=prior?.type==="ring" ? prior.current*360/prior.count : angle;
      if(angle-start>180)start+=360;
      if(start-angle>180)start-=360;
      const dots=Array.from({length:v.count},(_,i)=>{
        const theta=i*2*Math.PI/v.count;
        const x=100+76*Math.sin(theta), y=100-76*Math.cos(theta);
        return '<g class="'+(v.current===i?'lab-mark on':'lab-mark')+'"><circle cx="'+x+'" cy="'+y+'" r="11"/><text x="'+x+'" y="'+(y+4)+'">'+i+'</text></g>';
      }).join("");
      return '<div class="lab-clock"><svg viewBox="0 0 200 200" role="img" aria-label="Стрелка на отметке '+v.current+'"><circle class="lab-orbit" cx="100" cy="100" r="76"/>'+
        '<line class="lab-hand" style="--before:'+start+'deg;--after:'+angle+'deg" x1="100" x2="100" y1="100" y2="39"/><circle cx="100" cy="100" r="4" fill="currentColor"/>'+dots+
        '</svg><div class="lab-reading"><span>Остаток</span><strong>'+v.current+'</strong><span>по модулю '+v.count+'</span></div></div>';
    }
    if(v.type==="bars") {
      return '<div class="lab-bars">'+v.values.map(([label,value],j)=>{
        const old=prior?.type==="bars" ? (prior.values[j]?.[1]||0) : 0;
        return '<div class="lab-bar-row"><span>'+label+'</span><div class="lab-track"><i style="--start:'+old/v.max+';--end:'+value/v.max+'"></i></div><b>'+value+'</b></div>';
      }).join("")+'</div>';
    }
    if(v.type==="bytes"){
      return '<div class="lab-byte-groups">'+Array.from({length:v.count},(_,i)=>'<div><span>Блок '+(i+1)+'</span><div class="lab-byte-row">'+Array.from({length:16},(_,j)=>{
        const offset=i*16+j, on=offset<v.filled, fresh=on&&offset>=(prior?.filled||0);
        return '<i class="'+(on?'on':'')+(fresh?' fresh':'')+'" style="--delay:'+j*24+'ms" aria-hidden="true">'+(on?'▪':'·')+'</i>';
      }).join("")+'</div></div>').join("")+'</div>';
    }
    if(v.type==="flow") {
      return '<ol class="lab-flow">'+v.nodes.map(([label,value],j)=>{
        const cls=j===v.current?(v.reject?'stop':'current'):j<v.current?'passed':'pending';
        return '<li class="'+cls+'"><i aria-hidden="true">'+(cls==='stop'?'×':cls==='passed'?'✓':j+1)+'</i><span>'+label+'</span><b>'+value+'</b></li>';
      }).join("")+'</ol>';
    }
    return '<div class="lab-tiles '+(v.type==="pair"?'lab-pairs':'')+'" aria-label="'+(v.unit||"Сравнение записей")+'">'+v.values.map(([label,value],j)=>
      '<div class="lab-tile '+(v.type==="pair"||v.active.includes(j)?'on':'')+'"><span>'+label+'</span><b>'+value+'</b></div>').join("")+'</div>';
  }

  function paint(prior) {
    const frame=frames[index];
    stage.innerHTML=diagram(frame.view,prior);
    get(".lab-caption strong").textContent=frame.title;
    get(".lab-caption p").textContent=frame.text;
    get(".lab-count").textContent=(index+1)+" / "+frames.length;
    back.disabled=index===0;
    next.disabled=index===frames.length-1;
    play.textContent=timer!==null?"Ⅱ Пауза":next.disabled?"↺ Повторить":"▶ Воспроизвести";
  }
  function stop() { clearInterval(timer);timer=null; }
  function move(to) {
    const prior=frames[index].view;
    index=to;
    if(index===frames.length-1)stop();
    paint(prior);
  }
  function reset(){
    stop();index=0;
    const value=Number(input.value);
    frames=lesson.run(value);
    if(!control.values)get("output").textContent=value;
    paint(null);
  }
  input.addEventListener(control.values?"change":"input",reset);
  back.addEventListener("click",()=>{stop();if(index>0)move(index-1);});
  next.addEventListener("click",()=>{stop();if(index<frames.length-1)move(index+1);});
  play.addEventListener("click",()=>{
    if(timer!==null){stop();paint(frames[index].view);return;}
    if(index===frames.length-1)index=0;
    timer=setInterval(()=>move(index+1),1900);
    paint(frames[index].view);
  });
  document.addEventListener("visibilitychange",()=>{
    if(document.hidden&&timer!==null){stop();paint(frames[index].view);}
  });
  reset();
})();
