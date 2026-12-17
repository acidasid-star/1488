# CWE — шпаргалка по дефам RimWorld 1.6

Мини-справочник для тех, кто пишет XML впервые. Всё проверено на файлах ванили 1.6.

## Что такое деф

XML-файл в `Defs/`, описывающий объект игры: предмет, оружие, здание, рецепт,
исследование. Игра читает их при старте. Имя файла не важно (можно любое), важна
структура `<Defs> <ThingDef>...</ThingDef> </Defs>`.

## Наследование (ParentName / Name)

Базовый абстракт-деф задаётся с `Name` + `Abstract="True"`, дети наследуют через
`ParentName`. Название базового дефа — НЕ defName, в игре его не существует.

```xml
<ThingDef Name="CWE_BasePipeGun" ParentName="BaseHumanMakeableGun" Abstract="True">
  <costList><CWE_ScrapMetal>25</CWE_ScrapMetal></costList>
</ThingDef>

<ThingDef ParentName="CWE_BasePipeGun">
  <defName>CWE_Gun_PipeGun</defName>
  <label>pipe gun</label>
  ...
</ThingDef>
```

Чтобы **заменить** унаследованный список, а не дополнить: `<tags Inherit="False">`.

## Ванильные базовые дефы, которые используем

| База | Для чего |
|------|----------|
| `BaseHumanMakeableGun` | любое крафт-оружие (даёт качество, арт, крафт на столе) |
| `BaseBullet` | снаряды (пули, лучи) |
| `ResourceBase` | ресурсы (лом, крышки) |
| `BenchBase` | производственные здания-верстаки |

Все лежат в `Data/Core/Defs/ThingDefs_Misc/Weapons/BaseWeapons.xml`,
`ThingDefs_Items/Items_Resource_Base.xml`, `ThingDefs_Buildings/Buildings_Production.xml`.

## Анатомия дальнобойного оружия

```xml
<ThingDef ParentName="CWE_BasePipeGun">
  <defName>CWE_Gun_PipeGun</defName>
  <label>pipe gun</label>                       <!-- показывается в игре -->
  <description>...</description>
  <graphicData>
    <texPath>Things/Item/Equipment/WeaponRanged/CWE_PipeGun</texPath>  <!-- ПУТЬ БЕЗ .png -->
    <graphicClass>Graphic_Single</graphicClass>
  </graphicData>
  <statBases>                                    <!-- все числа тут -->
    <WorkToMake>3000</WorkToMake>                <!-- тики работы -->
    <Mass>1.3</Mass>
    <AccuracyTouch>0.72</AccuracyTouch>          <!-- точность: вблизи -->
    <AccuracyShort>0.60</AccuracyShort>          <!-- 0-10 клеток -->
    <AccuracyMedium>0.33</AccuracyMedium>        <!-- 10-25 -->
    <AccuracyLong>0.22</AccuracyLong>            <!-- 25+ -->
    <RangedWeapon_Cooldown>1.7</RangedWeapon_Cooldown>  <!-- сек между выстрелами -->
  </statBases>
  <verbs>                                        <!-- как стреляет -->
    <li>
      <verbClass>Verb_Shoot</verbClass>
      <defaultProjectile>CWE_Bullet_Small</defaultProjectile>  <!-- ссылка на снаряд -->
      <warmupTime>0.4</warmupTime>
      <range>23.9</range>
      <burstShotCount>3</burstShotCount>         <!-- только для очередей -->
      <ticksBetweenBurstShots>7</ticksBetweenBurstShots>
      <soundCast>Shot_Autopistol</soundCast>     <!-- звук из ванили -->
      <muzzleFlashScale>9</muzzleFlashScale>
    </li>
  </verbs>
  <tools>                                        <!-- рукопашная (стволом огреть) -->
    <li>
      <label>grip</label>
      <capacities><li>Blunt</li></capacities>
      <power>8</power>
      <cooldownTime>2</cooldownTime>
    </li>
  </tools>
</ThingDef>
```

Снаряд:

```xml
<ThingDef ParentName="BaseBullet">
  <defName>CWE_Bullet_Small</defName>
  <graphicData>
    <texPath>Things/Projectile/Bullet_Small</texPath>  <!-- ванильная текстура -->
    <graphicClass>Graphic_Single</graphicClass>
  </graphicData>
  <projectile>
    <damageDef>Bullet</damageDef>                <!-- тип урона -->
    <damageAmountBase>9</damageAmountBase>
    <speed>50</speed>
  </projectile>
</ThingDef>
```

## Рецепт

```xml
<RecipeDef>
  <defName>CWE_RecycleScrapToSteel</defName>
  <label>recycle scrap into steel</label>
  <description>...</description>
  <jobString>Recycling scrap metal.</jobString>   <!-- показывается над пешкой -->
  <workAmount>600</workAmount>
  <workSpeedStat>SmeltingSpeed</workSpeedStat>
  <ingredients>
    <li>
      <filter><thingDefs><li>CWE_ScrapMetal</li></thingDefs></filter>
      <count>10</count>
    </li>
  </ingredients>
  <products><Steel>12</Steel></products>          <!-- что получается -->
  <recipeUsers>                                    <!-- на каких столах доступно -->
    <li>CWE_SalvagerBench</li>
  </recipeUsers>
</RecipeDef>
```

`recipeUsers` — ключевой трюк: рецепт «прикрепляется» к верстаку, даже если
верстак из другого мода. Альтернатива — вписать `<recipes><li>...</li></recipes>`
в сам деф верстака.

## Исследование

```xml
<ResearchProjectDef>
  <defName>CWE_SalvageCrafting</defName>
  <label>salvage crafting</label>
  <description>...</description>
  <baseCost>400</baseCost>                        <!-- очков исследования -->
  <techLevel>Industrial</techLevel>
  <prerequisites><li>Gunsmithing</li></prerequisites>
  <researchViewX>11.0</researchViewX>             <!-- позиция на дереве -->
  <researchViewY>2.0</researchViewY>              <!-- X >= 30 для наших! -->
</ResearchProjectDef>
```

Ссылка на исследование в дефе предмета: `<researchPrerequisites><li>CWE_...</li></researchPrerequisites>`,
в рецепте: `<researchPrerequisite>CWE_...</researchPrerequisite>` (без s!).

## Локализация (DefInjected)

Дефы пишутся по-английски. Русский — отдельными файлами, путь зеркалит тип дефа:

```
Languages/Russian/DefInjected/ThingDef/CWE_Weapons.xml
```

```xml
<LanguageData>
  <CWE_Gun_PipeGun.label>трубчатый пистолет</CWE_Gun_PipeGun.label>
  <CWE_Gun_PipeGun.description>Однозарядный пистолет...</CWE_Gun_PipeGun.description>
</LanguageData>
```

## Частые ошибки (мы уже наступали)

1. Незакрытый тег `<li>` — игра не грузит файл молча, ищите в логе "XML error".
2. `texPath` с `.png` на конце или неверным регистром букв — текстура не найдётся.
3. Ссылка на несуществующий defName (опечатка) — красная ошибка при старте.
4. `Graphic_Multi` требует 4 файла с суффиксами `_north/_east/_south/_west`.
5. Рецепт без `recipeUsers` не появится ни на одном столе.
6. Проверяйте каждый XML: открыть в браузере или валидаторе — кавычки и теги.

## Чеклист перед коммитом/отправкой

- [ ] Все defName с префиксом CWE_
- [ ] XML валиден (парсер без ошибок)
- [ ] texPath соответствует реальному файлу Textures
- [ ] RU-перевод написан для новых label/description
- [ ] Баланс сверён с ванильным аналогом (±10-15%)
- [ ] Игра запускается без красных ошибок в логе
