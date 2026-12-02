"""前端第 5、6、8、10、13、14、16、18 章。

程式碼取自 git commit：W5～W18 是各章完成時的 commit，WP 是之後的 UI 打磨（版面、深色模式、載入／錯誤／空狀態）。
教材顯示打磨後的版本；只節錄部分內容、或刻意刪減的版本（先不含後面章節的功能）直接寫在這裡。
"""
from common import code, term, trouble
from gitsrc import WEB, Snap, check, shot, warn
from tutsite import points

A = "src/app"
WP = Snap(WEB, "feat: UI/UX polish across all pages")


# ───────────────────────── 第 5 章 登入頁、Token 與攔截器 ─────────────────────────
W5 = Snap(WEB, "feat: 登入頁、Token 與 HTTP 攔截器")
CH5_GOAL = ("""<p class="lead">做出登入頁：登入後把 token 存在 <code>sessionStorage</code>，之後每個 API 請求自動帶上 token；錯誤由攔截器統一顯示中文訊息。</p>
""" +
     shot("login.png", "登入頁（/login）") +
     """
<div class="meta"><span><b>預計時間</b> 2 小時</span><span><b>先完成</b> 後端第 4 章</span><span><b>對應 SPEC</b> 前端 4.1、第 7 節</span></div>""")

CH5 = [
    ("models", "API 型別", W5.add(f"{A}/core/api/models.ts", "typescript", "在最後加入") +
     points(
        "<code>Role</code> 用字串聯集型別 <code>'BUYER' | 'REVIEWER' | 'ADMIN'</code>，打錯字 TypeScript 會提醒。",
        "<code>ErrorResponse</code> 對應後端第 3 章的統一錯誤格式。")),

    ("auth", "AuthApiService 與 AuthService", W5.f(f"{A}/core/api/auth-api.service.ts", "typescript") +
     W5.f(f"{A}/core/auth/auth.service.ts", "typescript") +
     points(
        "HTTP 放在 <code>core/api</code>（AuthApiService），登入狀態放在 <code>core/auth</code>（AuthService），各做一件事。",
        "token 存 <code>sessionStorage</code>：關掉分頁就登出；重新整理頁面時用 <code>ensureUser()</code> 重新取得使用者。",
        "<code>switchMap</code>：等登入完成，再接著呼叫 <code>/auth/me</code>。")),

    ("interceptors", "HTTP 攔截器", W5.f(f"{A}/core/auth/auth.interceptor.ts", "typescript") +
     W5.f(f"{A}/core/notify/notification.service.ts", "typescript") +
     W5.f(f"{A}/core/http/error-messages.ts", "typescript") +
     WP.f(f"{A}/core/http/error.interceptor.ts", "typescript") +
     points(
        "攔截器就像每個請求都要經過的關卡：一個負責加 token，一個負責處理錯誤。",
        "401 時清除登入狀態並導回登入頁；登入 API 本身的 401 交給登入頁顯示「帳號或密碼錯誤」。",
        "處理完仍把錯誤丟回去，元件才能做自己的事（例如顯示表單欄位錯誤）。",
        "<code>SILENT_NOT_FOUND</code> 是一個 <code>HttpContextToken</code>，像貼在請求上的小標籤。之後的「查單一商品」「查單一文案」會貼上它：找不到時頁面自己顯示「找不到」的畫面，攔截器就不再跳提示，同一件事不會講兩次。")),

    ("config", "註冊攔截器", W5.f(f"{A}/app.config.ts", "typescript", "修改") +
     code("""
/* 錯誤提示訊息（NotificationService.error） */
.cc-snack-error {
  @include mat.snack-bar-overrides(
    (
      container-color: var(--mat-sys-error-container),
      supporting-text-color: var(--mat-sys-on-error-container),
      button-color: var(--mat-sys-on-error-container),
    )
  );
}""", "scss", path="src/styles.scss（在最後加入）") +
     points(
        "<code>withComponentInputBinding()</code>：網址參數（例如 <code>:id</code>）可以直接用 <code>input()</code> 取得，之後章節會用到。",
        "錯誤提示的顏色用 <code>mat.snack-bar-overrides()</code> 換成系統的 error-container 色，深色模式下也看得清楚。")),

    ("login", "登入頁", WP.f(f"{A}/features/auth/login/login.component.ts", "typescript") +
     WP.f(f"{A}/features/auth/login/login.component.html", "xml") +
     WP.f(f"{A}/features/auth/login/login.component.scss", "scss") +
     points(
        "Reactive Forms：欄位與驗證規則寫在 TypeScript，樣板用 <code>formControlName</code> 綁定。",
        "<code>nonNullable</code> 讓欄位的值不會是 null，型別比較好處理。",
        "送出時如果有欄位沒填好，用 <code>afterNextRender()</code> 等畫面顯示錯誤後，把焦點移到第一個有錯的欄位，用鍵盤或螢幕閱讀器的人才知道要改哪裡。",
        "整頁用 <code>&lt;main&gt;</code> 包起來、標題用 <code>&lt;h1&gt;</code>，背景是兩團淡淡的品牌色光暈（<code>radial-gradient</code> 搭配 <code>color-mix()</code>）。")),

    ("routes", "加上登入路由", W5.f(f"{A}/app.routes.ts", "typescript", "修改")),

    ("test", "測試", W5.f(f"{A}/core/auth/auth.service.spec.ts", "typescript") +
     WP.f(f"{A}/core/http/error.interceptor.spec.ts", "typescript") +
     W5.f(f"{A}/features/auth/login/login.component.spec.ts", "typescript") +
     term("npm test -- --watch=false") +
     check("<p>全部通過。</p>")),

    ("run", "試試看", term("npm start") +
     check("""<p>打開 <a href="http://localhost:4200/login" target="_blank" rel="noopener">http://localhost:4200/login</a>，用 <code>buyer@example.com</code>／<code>buyer123</code> 登入後會到品類頁。F12 → Network 可以看到請求帶著 <code>Authorization: Bearer …</code>。</p>
<p>輸入錯誤密碼會看到「帳號或密碼錯誤」。</p>""") +
     trouble("登入後品類頁顯示錯誤", "<p>後端還在第 1 章的版本（沒有登入 API），請先完成後端第 4 章並重新啟動後端。</p>")),

    ("commit", "提交到 Git", term("""git checkout -b feature/login
git add .
git commit -m "feat: 登入頁、Token 與 HTTP 攔截器"
git push -u origin feature/login""")),

]


# ───────────────────────── 第 6 章 路由守衛與角色選單 ─────────────────────────
W6 = Snap(WEB, "feat: 路由守衛與依角色顯示選單")
CH6_GOAL = ("""<p class="lead">沒登入不能進系統；不同角色看到不同選單；直接輸入沒有權限的網址會被擋下來。</p>
<div class="table-wrap"><table>
<tr><th>選單</th><th>BUYER</th><th>REVIEWER</th><th>ADMIN</th></tr>
<tr><td>商品、我的文案</td><td>✓</td><td></td><td>✓</td></tr>
<tr><td>待審核</td><td></td><td>✓</td><td>✓</td></tr>
<tr><td>後台：品類、法規規則、文案模板</td><td></td><td></td><td>✓</td></tr>
</table></div>
<div class="meta"><span><b>預計時間</b> 1.5 小時</span><span><b>對應 SPEC</b> 前端第 2、3 節</span></div>""")

CH6 = [
    ("guards", "路由守衛", WP.f(f"{A}/core/auth/auth.guards.ts", "typescript") +
     points(
        "Angular 19 用函式寫守衛（<code>CanActivateFn</code>），不用再寫 class。",
        "回傳 <code>UrlTree</code> 代表「改導到這個網址」。",
        "為什麼首頁導向不用 <code>redirectTo</code>？Router 會<b>先處理 redirect、再跑 guard</b>。重新整理頁面後 <code>user</code> signal 還是 null（<code>authGuard</code> 還沒呼叫 <code>ensureUser()</code>），這時讀 <code>user()!.role</code> 會出現 <code>Cannot read properties of null (reading 'role')</code>。改用 guard 就能等使用者載入完再導向。",
        "守衛只是讓畫面體驗更好，真正的權限由後端的 <code>@PreAuthorize</code> 決定。")),

    ("layout", "外框與選單", W6.f(f"{A}/core/layout/menu.ts", "typescript") +
     W6.f(f"{A}/core/layout/layout.component.ts", "typescript") +
     WP.f(f"{A}/core/layout/layout.component.html", "xml") +
     WP.f(f"{A}/core/layout/layout.component.scss", "scss") +
     points(
        "選單項目與可見角色寫成資料（<code>MENU_ITEMS</code>），用 <code>computed</code> 依目前角色過濾。",
        """<code>routerLinkActive</code> 會判斷目前所在的選單；<code>#rla="routerLinkActive"</code> 取得它的結果，用 <code>[activated]</code> 讓 Material 畫出淡紫色的選取底色，<code>ariaCurrentWhenActive="page"</code> 讓螢幕閱讀器念出「目前頁面」。""",
        """最上面的「跳到主要內容」連結平常藏起來，按 <kbd>Tab</kbd> 才出現，鍵盤使用者不必每頁都先經過整排選單；主要內容的 <code>&lt;main&gt;</code> 加 <code>tabindex="-1"</code> 才能接住焦點。""",
        "手機寬度時選單縮成只有圖示的窄欄（<code>@media (max-width: 720px)</code>），所以每個選單項目都加 <code>aria-label</code>，文字藏起來後仍念得出名稱；<code>mat-sidenav-container</code> 加 <code>autosize</code>，選單寬度改變時內容區會跟著重算。")),

    ("pages", "無權限頁與找不到頁面", WP.f(f"{A}/features/forbidden/forbidden.component.ts", "typescript") +
     code("""import { Component } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { RouterLink } from '@angular/router';

/** 找不到網址時顯示的頁面 */
@Component({
  selector: 'cc-not-found',
  imports: [RouterLink, MatButtonModule, MatIconModule],
  template: `
    <div class="cc-state cc-state--error">
      <mat-icon class="cc-state-icon" aria-hidden="true">search_off</mat-icon>
      <h1 class="cc-state-title">找不到這個頁面</h1>
      <p class="cc-tip">網址可能打錯了，或這個功能還沒完成。</p>
      <div class="cc-actions">
        <a mat-flat-button routerLink="/admin/categories">前往品類維護</a>
      </div>
    </div>
  `,
})
export class NotFoundComponent {}""", "typescript", path="src/app/features/not-found/not-found.component.ts") +
     points(
        "內容很短的元件可以把樣板直接寫在 <code>template</code>，不用另開 html 檔。",
        "兩個頁面都用第 2 章的 <code>cc-state cc-state--error</code>：圖示＋標題＋說明＋下一步按鈕，不只告訴使用者出錯，也告訴他接下來可以做什麼。")),

    ("routes", "重新整理路由", code("""import { Routes } from '@angular/router';

import { authGuard, homeRedirectGuard, roleGuard } from './core/auth/auth.guards';
import { LayoutComponent } from './core/layout/layout.component';

/**
 * 路由（前端 SPEC 第 3 節）。
 * 登入頁在外框之外；其他頁面都在 LayoutComponent 底下，先經過 authGuard 確認已登入，
 * 再用 roleGuard 檢查角色。
 */
export const routes: Routes = [
  {
    path: 'login',
    loadComponent: () => import('./features/auth/login/login.component').then((m) => m.LoginComponent),
    title: '登入',
  },
  {
    path: '',
    component: LayoutComponent,
    canActivate: [authGuard],
    children: [
      {
        // 首頁依角色導向：BUYER、ADMIN → 我的文案；REVIEWER → 待審核
        path: '',
        pathMatch: 'full',
        canActivate: [homeRedirectGuard],
        children: [],
      },
      {
        path: 'admin/categories',
        canActivate: [roleGuard(['ADMIN'])],
        loadComponent: () =>
          import('./features/admin/category-list/category-list.component').then((m) => m.CategoryListComponent),
        title: '品類維護',
      },
      {
        path: 'forbidden',
        loadComponent: () => import('./features/forbidden/forbidden.component').then((m) => m.ForbiddenComponent),
        title: '無權限',
      },
      {
        // 其他網址：顯示「找不到頁面」（放最後，前面的路由都沒對到才會到這裡）
        path: '**',
        loadComponent: () => import('./features/not-found/not-found.component').then((m) => m.NotFoundComponent),
        title: '找不到頁面',
      },
    ],
  },
];""", "typescript", path="src/app/app.routes.ts（改寫）") +
     W6.f(f"{A}/app.component.ts", "typescript", "改寫") +
     """
<p>刪除 <code>app.component.html</code> 與 <code>app.component.scss</code>：標題列已經搬到 LayoutComponent。</p>
""" +
     points(
        "登入頁在外框之外；其他頁面放在 LayoutComponent 的 children，先經過 <code>authGuard</code>。",
        "首頁用 <code>homeRedirectGuard</code> 依角色導向，路由本身沒有元件，所以寫 <code>children: []</code>。",
        "<code>**</code> 放最後：前面都沒對到才顯示「找不到頁面」。") +
     warn("<p>這一章結束時，採購人員的首頁 <code>/copies</code> 還沒做（第 13 章），所以會看到「找不到頁面」，這是正常的。</p>")),

    ("test", "測試", WP.f(f"{A}/core/auth/auth.guards.spec.ts", "typescript") +
     W6.f(f"{A}/core/layout/layout.component.spec.ts", "typescript") +
     W6.f(f"{A}/app.component.spec.ts", "typescript", "改寫") +
     term("npm test -- --watch=false") +
     check("<p>全部通過。</p>")),

    ("run", "試試看", check("""<ul class="plain">
<li>沒登入直接打開 <code>/admin/categories</code> → 被導到登入頁。</li>
<li>用 admin 登入 → 左側有 6 個選單。</li>
<li>用 buyer 登入後輸入 <code>/admin/categories</code> → 顯示「無權限」。</li>
</ul>""")),

    ("commit", "提交到 Git", term("""git checkout -b feature/guards
git add .
git commit -m "feat: 路由守衛與依角色顯示選單"
git push -u origin feature/guards""")),

]


# ───────────────────────── 第 8 章 商品表單 ─────────────────────────
W8 = Snap(WEB, "feat: 商品列表與商品表單")
CH8_GOAL = ("""<p class="lead">商品列表與商品表單：動態增減賣點、驗證規則和後端一致，後端回傳的欄位錯誤顯示在對應欄位。品類與通路選項都從 API 取得。</p>
""" +
     shot("product-form.png", "商品表單（/products/new）") +
     """
<div class="meta"><span><b>預計時間</b> 2～3 小時</span><span><b>先完成</b> 後端第 7 章</span><span><b>對應 SPEC</b> 前端 4.2</span></div>""")

CH8 = [
    ("models", "型別與 service", W8.add(f"{A}/core/api/models.ts", "typescript", "在最後加入") +
     WP.f(f"{A}/core/api/product.service.ts", "typescript") +
     W8.f(f"{A}/core/api/template.service.ts", "typescript") +
     points(
        "查詢參數用 <code>HttpParams</code> 組，不要自己拼網址字串。")),

    ("form-errors", "後端欄位錯誤 → 表單", W8.f(f"{A}/core/http/form-errors.ts", "typescript") +
     points(
        "後端 <code>VALIDATION_ERROR</code> 的 <code>details</code> 是「欄位 → 訊息」，欄位名稱和表單的 control 名稱相同，所以可以直接對應。",
        "樣板用 <code>control.getError('server')</code> 顯示。")),

    ("list", "商品列表", WP.f(f"{A}/features/products/product-list/product-list.component.ts", "typescript") +
     WP.f(f"{A}/features/products/product-list/product-list.component.html", "xml") +
     WP.f(f"{A}/features/products/product-list/product-list.component.scss", "scss") +
     "<p>Material 分頁器預設是英文（Items per page、1 – 20 of 35）。繼承 <code>MatPaginatorIntl</code> 改成中文，再在 <code>app.config.ts</code> 換掉預設的類別，全站的分頁器都會套用：</p>" +
     WP.f(f"{A}/core/i18n/zh-paginator-intl.ts", "typescript") +
     WP.f(f"{A}/app.config.ts", "typescript", "修改") +
     points(
        "<code>mat-paginator</code> 的 page 從 0 開始，和後端一致。",
        "第一次載入顯示骨架（<code>loaded</code>）；換頁時表格保留、上方顯示細進度條（<code>loading</code>），畫面不會整個閃一下。",
        "失敗時顯示錯誤畫面與「重新載入」，沒有商品時顯示空狀態與「新增商品」按鈕，寫法和第 2 章的品類列表一樣。",
        "<code>{ provide: MatPaginatorIntl, useClass: ZhPaginatorIntl }</code>：跟 Angular 說「需要 MatPaginatorIntl 時，給它 ZhPaginatorIntl」，這就是依賴注入可以替換實作的好處。")),

    ("form", "商品表單", WP.f(f"{A}/features/products/product-form/product-form.component.ts", "typescript") +
     WP.f(f"{A}/features/products/product-form/product-form.component.html", "xml") +
     WP.f(f"{A}/features/products/product-form/product-form.component.scss", "scss") +
     points(
        "賣點用 <code>FormArray</code>：可以 <code>push</code>、<code>removeAt</code>，最多 5 點。",
        "通路選項 = 該品類「啟用中模板」的通路，換品類時重新載入；前端不寫死任何通路或品類。",
        "新增與編輯共用同一個元件，用網址有沒有 <code>:id</code> 判斷。",
        "新增成功後記下商品 id（<code>productId</code>），再按儲存就改成更新，不會多建一筆；同時用 <code>Location.replaceState()</code> 把網址換成編輯頁，重新整理也不會變回空白表單。",
        "編輯時商品載入失敗會顯示錯誤畫面；如果是 404，或網址的 id 不是有效數字，改說「找不到這個商品」，不提供重新載入。<code>ProductService.get()</code> 帶了第 5 章的 <code>SILENT_NOT_FOUND</code>，攔截器不會再多跳一次提示。",
        "焦點管理：新增賣點後游標移到新欄位、刪除後移到前一點、送出有錯時移到第一個有錯的欄位。都用 <code>afterNextRender()</code> 等畫面更新完再移，因為新元素要畫出來才找得到。",
        "通路欄位下方的提示會依情況改變（還沒選品類／品類沒有模板／正常），使用者看到空的下拉選單時知道原因。")),

    ("routes", "路由與共用樣式", code("""import { Routes } from '@angular/router';

import { authGuard, homeRedirectGuard, roleGuard } from './core/auth/auth.guards';
import { LayoutComponent } from './core/layout/layout.component';

/**
 * 路由（前端 SPEC 第 3 節）。
 * 登入頁在外框之外；其他頁面都在 LayoutComponent 底下，先經過 authGuard 確認已登入，
 * 再用 roleGuard 檢查角色。
 */
export const routes: Routes = [
  {
    path: 'login',
    loadComponent: () => import('./features/auth/login/login.component').then((m) => m.LoginComponent),
    title: '登入',
  },
  {
    path: '',
    component: LayoutComponent,
    canActivate: [authGuard],
    children: [
      {
        // 首頁依角色導向：BUYER、ADMIN → 我的文案；REVIEWER → 待審核
        path: '',
        pathMatch: 'full',
        canActivate: [homeRedirectGuard],
        children: [],
      },
      {
        path: 'products',
        canActivate: [roleGuard(['BUYER', 'ADMIN'])],
        loadComponent: () =>
          import('./features/products/product-list/product-list.component').then((m) => m.ProductListComponent),
        title: '商品',
      },
      {
        path: 'products/new',
        canActivate: [roleGuard(['BUYER', 'ADMIN'])],
        loadComponent: () =>
          import('./features/products/product-form/product-form.component').then((m) => m.ProductFormComponent),
        title: '新增商品',
      },
      {
        path: 'products/:id/edit',
        canActivate: [roleGuard(['BUYER', 'ADMIN'])],
        loadComponent: () =>
          import('./features/products/product-form/product-form.component').then((m) => m.ProductFormComponent),
        title: '編輯商品',
      },
      {
        path: 'admin/categories',
        canActivate: [roleGuard(['ADMIN'])],
        loadComponent: () =>
          import('./features/admin/category-list/category-list.component').then((m) => m.CategoryListComponent),
        title: '品類維護',
      },
      {
        path: 'forbidden',
        loadComponent: () => import('./features/forbidden/forbidden.component').then((m) => m.ForbiddenComponent),
        title: '無權限',
      },
      {
        // 其他網址：顯示「找不到頁面」（放最後，前面的路由都沒對到才會到這裡）
        path: '**',
        loadComponent: () => import('./features/not-found/not-found.component').then((m) => m.NotFoundComponent),
        title: '找不到頁面',
      },
    ],
  },
];""", "typescript", path="src/app/app.routes.ts（修改）") +
     code("""
.cc-error {
  color: var(--mat-sys-error);
}

/* 分頁器在手機上：文字改 16px 後放不下，縮小「第 1 – 20 筆」左右的留白，避免斷行 */
@media (max-width: 599px) {
  // 多一層 .mat-mdc-paginator 提高權重：Material 元件樣式比全域樣式晚載入，同權重會蓋掉這裡
  .mat-mdc-paginator .mat-mdc-paginator-range-label {
    margin: 0 var(--cc-space-sm);
    white-space: nowrap;
  }
}""", "scss", path="src/styles.scss（在最後加入）")),

    ("test", "測試", code("""import { HttpErrorResponse } from '@angular/common/http';
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { provideRouter } from '@angular/router';
import { of, throwError } from 'rxjs';

import { CategoryService } from '../../../core/api/category.service';
import { Product } from '../../../core/api/models';
import { ProductService } from '../../../core/api/product.service';
import { TemplateService } from '../../../core/api/template.service';
import { NotificationService } from '../../../core/notify/notification.service';
import { ProductFormComponent } from './product-form.component';

describe('ProductFormComponent', () => {
  let fixture: ComponentFixture<ProductFormComponent>;
  let component: ProductFormComponent;
  let productSpy: jasmine.SpyObj<ProductService>;

  beforeEach(async () => {
    productSpy = jasmine.createSpyObj<ProductService>('ProductService', ['create', 'update', 'get']);
    const categorySpy = jasmine.createSpyObj<CategoryService>('CategoryService', ['list']);
    categorySpy.list.and.returnValue(
      of([{ id: 1, code: 'FOOD', name: '食品', legalSummary: null, brandGuide: null, enabled: true }]),
    );
    const templateSpy = jasmine.createSpyObj<TemplateService>('TemplateService', ['list']);
    templateSpy.list.and.returnValue(
      of([
        { id: 1, categoryId: 1, categoryName: '食品', channel: '電商', templateBody: '', fewShotExamples: [], version: 1, enabled: true },
        { id: 2, categoryId: 1, categoryName: '食品', channel: '電商', templateBody: '', fewShotExamples: [], version: 1, enabled: true },
        { id: 3, categoryId: 1, categoryName: '食品', channel: '門市', templateBody: '', fewShotExamples: [], version: 1, enabled: false },
      ]),
    );

    await TestBed.configureTestingModule({
      imports: [ProductFormComponent],
      providers: [
        provideRouter([]),
        provideNoopAnimations(),
        { provide: ProductService, useValue: productSpy },
        { provide: CategoryService, useValue: categorySpy },
        { provide: TemplateService, useValue: templateSpy },
        { provide: NotificationService, useValue: jasmine.createSpyObj('NotificationService', ['info', 'error']) },
      ],
    }).compileComponents();
    fixture = TestBed.createComponent(ProductFormComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  function fillValid(): void {
    component.form.patchValue({ categoryId: 1, name: '冷泡烏龍茶包', channel: '電商' });
    component.sellingPoints.at(0).setValue('冷泡 4 小時');
  }

  it('選品類後，通路選項是啟用中模板的通路（去除重複）', () => {
    component.form.controls.categoryId.setValue(1);
    expect(component.channels()).toEqual(['電商']);
  });

  it('賣點最多 5 點', () => {
    for (let i = 0; i < 10; i++) {
      component.addPoint();
    }
    expect(component.sellingPoints.length).toBe(5);
    expect(component.canAddPoint()).toBeFalse();
  });

  it('必填欄位沒填時不送出', () => {
    component.save();
    expect(productSpy.create).not.toHaveBeenCalled();
  });

  it('送出時空白的選填欄位轉成 null', () => {
    productSpy.create.and.returnValue(of({ id: 9, name: '冷泡烏龍茶包' } as Product));
    fillValid();
    component.save();
    expect(productSpy.create).toHaveBeenCalledWith(
      jasmine.objectContaining({ name: '冷泡烏龍茶包', spec: null, sellingPoints: ['冷泡 4 小時'] }),
    );
    expect(component.saved()?.id).toBe(9);
  });

  it('新增成功後再按儲存，改成更新同一筆商品（不會多建一筆）', () => {
    productSpy.create.and.returnValue(of({ id: 9, name: '冷泡烏龍茶包' } as Product));
    productSpy.update.and.returnValue(of({ id: 9, name: '冷泡烏龍茶包 v2' } as Product));
    fillValid();
    component.save();
    component.form.controls.name.setValue('冷泡烏龍茶包 v2');
    component.save();
    expect(productSpy.create).toHaveBeenCalledTimes(1);
    expect(productSpy.update).toHaveBeenCalledWith(9, jasmine.objectContaining({ name: '冷泡烏龍茶包 v2' }));
    expect(component.isEdit()).toBeTrue();
  });

  it('通路提示：沒選品類時請使用者先選品類', () => {
    expect(component.channelHint()).toContain('請先選擇品類');
    component.form.controls.categoryId.setValue(1);
    expect(component.channelHint()).toContain('啟用中的文案模板');
  });

  it('後端 VALIDATION_ERROR 的 details 會顯示在對應欄位', () => {
    productSpy.create.and.returnValue(
      throwError(
        () =>
          new HttpErrorResponse({
            status: 400,
            error: { code: 'VALIDATION_ERROR', message: '欄位驗證失敗', details: { categoryId: '品類不存在或已停用' } },
          }),
      ),
    );
    fillValid();
    component.save();
    expect(component.form.controls.categoryId.getError('server')).toBe('品類不存在或已停用');
  });
});

describe('ProductFormComponent（編輯模式）', () => {
  it('商品載入失敗時顯示錯誤狀態，重新載入成功後顯示表單', async () => {
    const productSpy = jasmine.createSpyObj<ProductService>('ProductService', ['create', 'update', 'get']);
    productSpy.get.and.returnValue(throwError(() => new HttpErrorResponse({ status: 500 })));
    const categorySpy = jasmine.createSpyObj<CategoryService>('CategoryService', ['list']);
    categorySpy.list.and.returnValue(of([]));
    const templateSpy = jasmine.createSpyObj<TemplateService>('TemplateService', ['list']);
    templateSpy.list.and.returnValue(of([]));

    await TestBed.configureTestingModule({
      imports: [ProductFormComponent],
      providers: [
        provideRouter([]),
        provideNoopAnimations(),
        { provide: ProductService, useValue: productSpy },
        { provide: CategoryService, useValue: categorySpy },
        { provide: TemplateService, useValue: templateSpy },
        { provide: NotificationService, useValue: jasmine.createSpyObj('NotificationService', ['info', 'error']) },
      ],
    }).compileComponents();
    const fixture = TestBed.createComponent(ProductFormComponent);
    fixture.componentRef.setInput('id', '5');
    fixture.detectChanges();

    const element: HTMLElement = fixture.nativeElement;
    expect(fixture.componentInstance.productLoadFailed()).toBeTrue();
    expect(element.querySelector('[role="alert"]')?.textContent).toContain('無法載入商品資料');
    expect(element.querySelector('form')).toBeNull();

    productSpy.get.and.returnValue(
      of({ id: 5, categoryId: 1, name: '雙纖綠茶', sellingPoints: ['回甘'], channel: '電商' } as Product),
    );
    fixture.componentInstance.loadProduct();
    fixture.detectChanges();
    expect(element.querySelector('form')).not.toBeNull();
    expect(fixture.componentInstance.form.controls.name.value).toBe('雙纖綠茶');
  });

  /** 用指定的網址 id 開啟編輯頁；get 回 404 */
  async function openWithNotFound(id: string): Promise<{ element: HTMLElement; productSpy: jasmine.SpyObj<ProductService> }> {
    const productSpy = jasmine.createSpyObj<ProductService>('ProductService', ['create', 'update', 'get']);
    productSpy.get.and.returnValue(throwError(() => new HttpErrorResponse({ status: 404 })));
    const categorySpy = jasmine.createSpyObj<CategoryService>('CategoryService', ['list']);
    categorySpy.list.and.returnValue(of([]));
    const templateSpy = jasmine.createSpyObj<TemplateService>('TemplateService', ['list']);
    templateSpy.list.and.returnValue(of([]));

    await TestBed.configureTestingModule({
      imports: [ProductFormComponent],
      providers: [
        provideRouter([]),
        provideNoopAnimations(),
        { provide: ProductService, useValue: productSpy },
        { provide: CategoryService, useValue: categorySpy },
        { provide: TemplateService, useValue: templateSpy },
        { provide: NotificationService, useValue: jasmine.createSpyObj('NotificationService', ['info', 'error']) },
      ],
    }).compileComponents();
    const fixture = TestBed.createComponent(ProductFormComponent);
    fixture.componentRef.setInput('id', id);
    fixture.detectChanges();
    return { element: fixture.nativeElement, productSpy };
  }

  it('商品不存在（404）時顯示「找不到這個商品」，不提供重新載入', async () => {
    const { element } = await openWithNotFound('999');
    const alert = element.querySelector('[role="alert"]');
    expect(alert?.textContent).toContain('找不到這個商品');
    expect(alert?.textContent).not.toContain('重新載入');
    expect(element.querySelector('form')).toBeNull();
  });

  it('網址的 id 不是有效數字時，不呼叫 API，直接顯示「找不到這個商品」', async () => {
    const { element, productSpy } = await openWithNotFound('abc');
    expect(productSpy.get).not.toHaveBeenCalled();
    expect(element.querySelector('[role="alert"]')?.textContent).toContain('找不到這個商品');
  });
});""", "typescript", path="src/app/features/products/product-form/product-form.component.spec.ts") +
     term("npm test -- --watch=false") +
     check("<p>全部通過。</p>")),

    ("run", "試試看", check("<p>buyer 登入 → 商品 → 新增商品。不填品名按儲存會顯示「請輸入品名」；賣點按到第 5 點後「新增賣點」變成不能按；儲存成功後出現「用模板生成文案／匯入現成文案」（第 13 章才會做這兩頁），網址也變成 <code>/products/{id}/edit</code>。</p><p>把網址改成 <code>/products/999/edit</code>，畫面顯示「找不到這個商品」，而且右下角沒有另外跳出錯誤提示。商品列表下方的分頁器顯示「第 1 – 20 筆，共 N 筆」。</p>")),

    ("commit", "提交到 Git", term("""git checkout -b feature/product-form
git add .
git commit -m "feat: 商品列表與商品表單"
git push -u origin feature/product-form""")),

]


# ───────────────────────── 第 10 章 風險標色元件 ─────────────────────────
W10 = Snap(WEB, "feat: 風險標色元件與共用元件")
CH10_GOAL = ("""<p class="lead">做出前端最關鍵的元件 <code>cc-highlighted-text</code>：依後端的 findings 把文案切成片段，風險片段依等級標色。位置是 UTF-16 index，含 emoji 也不能錯位。</p>
<div class="table-wrap"><table>
<tr><th>等級</th><th>標色</th><th>文字標籤</th></tr>
<tr><td>HIGH</td><td>紅色底</td><td>高風險：涉及醫療效能，必須修改</td></tr>
<tr><td>MEDIUM</td><td>橘色底</td><td>中風險：可能不實、誇張或易生誤解，建議修改</td></tr>
<tr><td>HINT</td><td>黃色波浪底線</td><td>提示：需備妥佐證資料</td></tr>
</table></div>
<div class="meta"><span><b>預計時間</b> 2 小時</span><span><b>對應 SPEC</b> 前端 5.1、第 6 節</span></div>""")

CH10 = [
    ("models", "型別與顯示文字", W10.add(f"{A}/core/api/models.ts", "typescript", "在最後加入") +
     W10.f(f"{A}/shared/labels.ts", "typescript") +
     points(
        "風險等級與狀態的中文是畫面用語（前端 SPEC 第 6 節），不是法規內容，可以放在前端。")),

    ("segments", "切割規則", W10.f(f"{A}/shared/highlighted-text/segments.ts", "typescript") +
     points(
        "<code>slice</code> 用的是 UTF-16 index，和後端 Java 一樣。",
        "不要用 <code>Array.from(text)</code> 或 <code>[...text]</code>：它們以「字」為單位，emoji 會被算成 1，位置就錯了。",
        "把切割寫成純函式，不用啟動元件就能測試。")),

    ("component", "標色元件", WP.f(f"{A}/shared/highlighted-text/highlighted-text.component.ts", "typescript") +
     WP.f(f"{A}/shared/highlighted-text/highlighted-text.component.html", "xml") +
     WP.f(f"{A}/shared/highlighted-text/highlighted-text.component.scss", "scss") +
     points(
        "片段用樣板插值 <code>{{ segment.text }}</code> 輸出，不用 <code>innerHTML</code>，文案裡的 HTML 不會被執行。",
        "換行用 CSS <code>white-space: pre-wrap</code> 呈現；樣板刻意寫在同一行，避免多出空白。",
        "風險片段是 <code>&lt;button&gt;</code>，可以用鍵盤操作，也有文字標籤（顏色不是唯一的辨識方式）。",
        "三種等級除了底色不同，底線也不同：高風險實線、需注意虛線、提示波浪線，色弱的人也分得出來。",
        "滑鼠移上去或用鍵盤聚焦時，<code>matTooltip</code> 顯示「字句」等級｜法規依據：原因。<code>aria-label</code> 用同一段文字，而且要包含字句本身：它會取代按鈕裡的文字，少了字句，螢幕閱讀器就念不出是哪幾個字。",
        "<code>aria-pressed</code> 告訴螢幕閱讀器哪一個片段目前被選取。")),

    ("shared", "其他共用元件", WP.f(f"{A}/shared/risk-badge/risk-badge.component.ts", "typescript") +
     WP.f(f"{A}/shared/status-badge/status-badge.component.ts", "typescript") +
     WP.f(f"{A}/shared/disclaimer/disclaimer.component.ts", "typescript") +
     W10.f(f"{A}/shared/confirm-dialog/confirm-dialog.component.ts", "typescript") +
     points(
        "風險顏色直接用第 2 章的語意色：違規（HIGH）用 <code>--mat-sys-error-container</code>，需注意（MEDIUM）與提示（HINT）用 <code>--cc-warning</code> 系列，通過用 <code>--cc-success</code>。不另外寫色碼，深色與高對比模式會自動切換。",
        "風險標籤是「圖示＋文字＋顏色」三者一起出現；<code>count</code> 有值時顯示數量，例如「高風險 2」。<code>PASS</code>（通過）給文案列表用，<code>ALLOW</code>（白名單）給第 18 章的規則列表用。",
        "確認對話框之後用在「退回必填理由」。")),

    ("test", "測試", code(r"""import { ComponentFixture, TestBed } from '@angular/core/testing';

import { Finding } from '../../core/api/models';
import { HighlightedTextComponent } from './highlighted-text.component';
import { toSegments } from './segments';

function finding(id: number, start: number, end: number, text: string, level: Finding['riskLevel'] = 'HIGH'): Finding {
  return {
    id,
    start,
    end,
    matchedText: text,
    riskLevel: level,
    detector: 'RULE',
    legalBasis: '準則第 5 條',
    reason: '測試理由',
    suggestion: null,
  };
}

/** 前端 CLAUDE.md 規定的情境：多筆不重疊、相鄰、emoji 與全形字、空 findings */
describe('toSegments（切割規則）', () => {
  it('空 findings：整段都是一般文字', () => {
    expect(toSegments('清爽好喝', [])).toEqual([{ text: '清爽好喝', finding: null }]);
  });

  it('多筆不重疊：依位置切成一般與風險片段（輸入順序打亂也一樣）', () => {
    const text = '幫你降血壓，也能改善便秘。';
    const a = finding(1, 2, 5, '降血壓');
    const b = finding(2, 8, 12, '改善便秘');

    const segments = toSegments(text, [b, a]);

    expect(segments.map((s) => s.text)).toEqual(['幫你', '降血壓', '，也能', '改善便秘', '。']);
    expect(segments[1].finding).toBe(a);
    expect(segments[3].finding).toBe(b);
  });

  it('相鄰的 finding：中間沒有空的一般片段', () => {
    const segments = toSegments('最佳降血壓', [finding(1, 0, 2, '最佳', 'HINT'), finding(2, 2, 5, '降血壓')]);
    expect(segments.map((s) => s.text)).toEqual(['最佳', '降血壓']);
  });

  it('含 emoji 與全形字：位置是 UTF-16 index，用 slice 切不會錯位', () => {
    // 🍵 在 UTF-16 佔 2 個位置，所以「１００％」從 index 2 開始
    const text = '🍵１００％台灣茶，每天一杯控制血壓😊';
    const segments = toSegments(text, [finding(1, 2, 6, '１００％', 'HINT'), finding(2, 14, 18, '控制血壓')]);

    expect(segments.map((s) => s.text)).toEqual(['🍵', '１００％', '台灣茶，每天一杯', '控制血壓', '😊']);
  });

  it('萬一重疊：後面那筆從前一筆的 end 開始，並在 console 警告', () => {
    spyOn(console, 'warn');
    const segments = toSegments('降血壓血糖', [finding(1, 0, 3, '降血壓'), finding(2, 2, 5, '壓血糖')]);

    expect(segments.map((s) => s.text)).toEqual(['降血壓', '血糖']);
    expect(console.warn).toHaveBeenCalled();
  });
});

describe('HighlightedTextComponent', () => {
  let fixture: ComponentFixture<HighlightedTextComponent>;

  beforeEach(() => {
    fixture = TestBed.createComponent(HighlightedTextComponent);
  });

  it('風險片段依等級加上 class，並有文字標籤（不只靠顏色）', () => {
    fixture.componentRef.setInput('text', '標題\n幫你降血壓');
    fixture.componentRef.setInput('findings', [finding(7, 5, 8, '降血壓')]);
    fixture.detectChanges();

    const risk: HTMLElement = fixture.nativeElement.querySelector('.risk');
    expect(risk.textContent).toBe('降血壓');
    expect(risk.classList).toContain('high');
    expect(risk.getAttribute('aria-label')).toContain('高風險');
    // aria-label 會取代按鈕文字，必須包含字句本身，螢幕閱讀器才念得出是哪幾個字
    expect(risk.getAttribute('aria-label')).toContain('「降血壓」');
  });

  it('點擊風險片段送出 findingClick', () => {
    fixture.componentRef.setInput('text', '幫你降血壓');
    fixture.componentRef.setInput('findings', [finding(7, 2, 5, '降血壓')]);
    fixture.detectChanges();
    let clicked: number | undefined;
    fixture.componentInstance.findingClick.subscribe((id) => (clicked = id));

    fixture.nativeElement.querySelector('.risk').click();

    expect(clicked).toBe(7);
  });

  it('文案裡的 HTML 會被當成文字顯示，不會被執行', () => {
    fixture.componentRef.setInput('text', '<img src=x onerror=alert(1)>好喝');
    fixture.detectChanges();

    expect(fixture.nativeElement.querySelector('img')).toBeNull();
    expect(fixture.nativeElement.textContent).toContain('<img src=x onerror=alert(1)>');
  });
});""", "typescript", path="src/app/shared/highlighted-text/highlighted-text.component.spec.ts") +
     points(
        "CLAUDE.md 規定的情境：多筆不重疊、相鄰、含 emoji 與全形字、空 findings。另外測了重疊、點擊與 XSS。") +
     term("npm test -- --watch=false") +
     check("<p>全部通過。</p>")),

    ("commit", "提交到 Git", term("""git checkout -b feature/highlighted-text
git add .
git commit -m "feat: 風險標色元件與共用元件"
git push -u origin feature/highlighted-text""")),

]


# ───────────────────────── 第 13 章 新增文案與文案編輯器 ─────────────────────────
W13 = Snap(WEB, "feat: 新增文案（生成與匯入）與文案編輯器")
CH13_GOAL = ("""<p class="lead">前端最核心的頁面：新增文案（生成或匯入）、文案編輯器（標色檢視、檢核結果、編輯成新版本、一鍵採用建議）、我的文案列表。</p>
""" +
     shot("copy-editor.png", "文案編輯器（/copies/:id）：左邊標色、右邊檢核結果，點標色片段會定位到右邊的說明") +
     """
<div class="meta"><span><b>預計時間</b> 3～4 小時</span><span><b>先完成</b> 後端第 12 章</span><span><b>對應 SPEC</b> 前端 4.3、4.4</span></div>""")

CH13 = [
    ("models", "型別與 CopyService", W13.add(f"{A}/core/api/models.ts", "typescript", "在最後加入") +
     code("""import { HttpClient, HttpContext, HttpParams } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { SILENT_NOT_FOUND } from '../http/error.interceptor';
import { API_BASE_URL } from './api.config';
import {
  CopyContent,
  CopyDetail,
  CopyStatus,
  CopySummary,
  GenerateCopyRequest,
  ImportCopyRequest,
  PageResponse,
} from './models';

@Injectable({ providedIn: 'root' })
export class CopyService {
  private readonly http = inject(HttpClient);
  private readonly url = `${API_BASE_URL}/copies`;

  /** status 不傳代表全部狀態 */
  list(status: CopyStatus | null, page: number, size: number): Observable<PageResponse<CopySummary>> {
    let params = new HttpParams().set('page', page).set('size', size);
    if (status) {
      params = params.set('status', status);
    }
    return this.http.get<PageResponse<CopySummary>>(this.url, { params });
  }

  /** 單一文案；404 不跳提示，由文案編輯器顯示「找不到這份文案」畫面 */
  get(id: number): Observable<CopyDetail> {
    const context = new HttpContext().set(SILENT_NOT_FOUND, true);
    return this.http.get<CopyDetail>(`${this.url}/${id}`, { context });
  }

  generate(request: GenerateCopyRequest): Observable<CopyDetail> {
    return this.http.post<CopyDetail>(`${this.url}/generate`, request);
  }

  importCopy(request: ImportCopyRequest): Observable<CopyDetail> {
    return this.http.post<CopyDetail>(`${this.url}/import`, request);
  }

  check(id: number): Observable<CopyDetail> {
    return this.http.post<CopyDetail>(`${this.url}/${id}/check`, {});
  }

  addVersion(id: number, content: CopyContent): Observable<CopyDetail> {
    return this.http.post<CopyDetail>(`${this.url}/${id}/versions`, content);
  }
}""", "typescript", path="src/app/core/api/copy.service.ts") +
     points(
        "<code>CopyDetail</code> 的欄位對照後端 SPEC 7.3 的回應範例。")),

    ("copy-text", "採用建議的文字處理", WP.f(f"{A}/features/copies/copy-text.ts", "typescript") +
     code(r"""import { Finding, VersionContent } from '../../core/api/models';
import { applyReplacement, extractExamples, extractReplacement, locateFinding } from './copy-text';

const version: VersionContent = {
  versionNo: 1,
  title: '🍵冷泡烏龍',
  bullets: ['１００％台灣茶', '冷熱皆宜', '方便攜帶'],
  description: '每天一杯控制血壓',
  fullText: '🍵冷泡烏龍\n１００％台灣茶\n冷熱皆宜\n方便攜帶\n每天一杯控制血壓',
  createdAt: '',
};

function finding(start: number, end: number): Finding {
  return {
    id: 1,
    start,
    end,
    matchedText: version.fullText.slice(start, end),
    riskLevel: 'HIGH',
    detector: 'RULE',
    legalBasis: 'x',
    reason: 'x',
    suggestion: null,
  };
}

describe('extractReplacement', () => {
  it('「改為「…」」取出括號內文字', () => {
    expect(extractReplacement('改為「營養補給」')).toBe('營養補給');
  });

  it('說明性的建議回傳 null', () => {
    expect(extractReplacement('改為描述口感，例如「清爽順口」')).toBeNull();
    expect(extractReplacement('刪除此宣稱')).toBeNull();
    expect(extractReplacement(null)).toBeNull();
  });
});

describe('applyReplacement', () => {
  it('替換賣點裡的片段（emoji 佔兩個位置也算得對）', () => {
    // 「🍵冷泡烏龍」佔 6 個位置（emoji 算 2），加上 \n 後，「１００％」在 index 7～11
    const result = applyReplacement(version, finding(7, 11), '嚴選');
    expect(result?.bullets[0]).toBe('嚴選台灣茶');
    expect(result?.title).toBe('🍵冷泡烏龍');
  });

  it('替換描述裡的片段', () => {
    const start = version.fullText.indexOf('控制血壓');
    const result = applyReplacement(version, finding(start, start + 4), '暢快解渴');
    expect(result?.description).toBe('每天一杯暢快解渴');
  });

  it('跨越兩個欄位時回傳 null', () => {
    expect(applyReplacement(version, finding(5, 9), 'x')).toBeNull();
  });
});

describe('extractExamples', () => {
  it('取出所有「…」裡的例句', () => {
    expect(extractExamples('刪除疾病族群訴求，改為一般族群，例如「全家人」「上班族」')).toEqual(['全家人', '上班族']);
    expect(extractExamples('改為「營養補給」')).toEqual(['營養補給']);
  });

  it('沒有例句時回傳空陣列', () => {
    expect(extractExamples('刪除此宣稱')).toEqual([]);
    expect(extractExamples(null)).toEqual([]);
  });
});

describe('locateFinding', () => {
  it('換算成欄位與欄位內的位置', () => {
    const start = version.fullText.indexOf('控制血壓');
    expect(locateFinding(version, finding(start, start + 4))).toEqual({ field: 4, start: 4, end: 8 });
    expect(locateFinding(version, finding(7, 11))).toEqual({ field: 1, start: 0, end: 4 });
  });

  it('跨越兩個欄位時回傳 null', () => {
    expect(locateFinding(version, finding(5, 9))).toBeNull();
  });
});""", "typescript", path="src/app/features/copies/copy-text.spec.ts") +
     points(
        "建議剛好寫成「改為「…」」才能直接替換，其他寫法是說明，只能複製（前端 SPEC 4.4）。",
        "替換時要把 fullText 的位置換回標題、賣點、描述三個欄位；跨欄位就放棄替換。")),

    ("finding-list", "檢核結果清單", code("""import { Component, input, output } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';

import { Finding } from '../../../core/api/models';
import { RiskBadgeComponent } from '../../../shared/risk-badge/risk-badge.component';
import { extractExamples, extractReplacement } from '../copy-text';

/**
 * 檢核結果清單（依出現位置排序）。文案編輯器與審核頁共用；readonly 時不顯示操作按鈕。
 */
@Component({
  selector: 'cc-finding-list',
  imports: [MatButtonModule, MatIconModule, RiskBadgeComponent],
  templateUrl: './finding-list.component.html',
  styleUrl: './finding-list.component.scss',
})
export class FindingListComponent {
  readonly findings = input<Finding[]>([]);
  readonly activeFindingId = input<number | null>(null);
  readonly readonly = input(false);
  readonly busy = input(false);
  /** 左欄是否在編輯表單模式 */
  readonly editing = input(false);
  /** 正在「修改這裡」的 finding，它的例句會顯示成按鈕 */
  readonly editingFindingId = input<number | null>(null);

  readonly selectFinding = output<number>();
  readonly adopt = output<Finding>();
  readonly editAt = output<Finding>();
  readonly useExample = output<string>();

  canAdopt(finding: Finding): boolean {
    return extractReplacement(finding.suggestion) !== null;
  }

  examplesOf(finding: Finding): string[] {
    return extractExamples(finding.suggestion);
  }
}""", "typescript", path="src/app/features/copies/finding-list/finding-list.component.ts") +
     code("""@if (findings().length === 0) {
  <div class="empty" role="status">
    <cc-risk-badge level="PASS" />
    <p>沒有發現風險詞句。</p>
  </div>
}
<ol class="list">
  @for (f of findings(); track f.id) {
    <!-- 整張卡片可點（滑鼠）；鍵盤用 Tab 到卡片後按 Enter／空白鍵，同樣會定位到原文 -->
    <li
      [id]="'finding-' + f.id"
      class="item"
      [class.high]="f.riskLevel === 'HIGH'"
      [class.medium]="f.riskLevel === 'MEDIUM'"
      [class.hint]="f.riskLevel === 'HINT'"
      [class.active]="f.id === activeFindingId()"
      [attr.aria-current]="f.id === activeFindingId() ? 'true' : null"
      tabindex="0"
      (click)="selectFinding.emit(f.id)"
      (keydown.enter)="$event.target === $event.currentTarget && selectFinding.emit(f.id)"
      (keydown.space)="$event.target === $event.currentTarget && selectFinding.emit(f.id); $event.target === $event.currentTarget && $event.preventDefault()">
      <div class="head">
        <cc-risk-badge [level]="f.riskLevel" />
        <strong class="matched">「{{ f.matchedText }}」</strong>
        <span class="detector">{{ f.detector === 'RULE' ? '規則' : 'AI 判斷' }}</span>
      </div>
      <dl>
        <dt>條文依據</dt>
        <dd>{{ f.legalBasis }}</dd>
        <dt>理由</dt>
        <dd>{{ f.reason }}</dd>
      </dl>
      @if (f.suggestion) {
        <div class="suggestion">
          <span class="suggestion-label">
            <mat-icon aria-hidden="true">lightbulb</mat-icon>改寫建議
          </span>
          <p>{{ f.suggestion }}</p>
        </div>
      }
      @if (!readonly()) {
        <div class="actions">
          <!-- 編輯中不提供「採用建議」：它會直接存新版本，蓋掉表單裡還沒儲存的修改 -->
          @if (!editing() && canAdopt(f)) {
            <button mat-flat-button type="button" [disabled]="busy()" (click)="adopt.emit(f); $event.stopPropagation()">
              <mat-icon aria-hidden="true">auto_fix_high</mat-icon>
              採用建議
            </button>
          } @else {
            <button mat-stroked-button type="button" [disabled]="busy()" (click)="editAt.emit(f); $event.stopPropagation()">
              <mat-icon aria-hidden="true">edit</mat-icon>
              修改這裡
            </button>
          }
        </div>
        @if (f.id === editingFindingId() && examplesOf(f).length > 0) {
          <div class="examples">
            <span>套用例句：</span>
            @for (example of examplesOf(f); track example) {
              <button mat-stroked-button type="button" (click)="useExample.emit(example); $event.stopPropagation()">
                {{ example }}
              </button>
            }
          </div>
        }
      }
    </li>
  }
</ol>""", "xml", path="src/app/features/copies/finding-list/finding-list.component.html") +
     code(""".list {
  list-style: none;
  padding: 0;
  margin: 0;
  display: grid;
  gap: var(--cc-space-md);
}

/* 每筆結果一張卡片；左側色條＋等級標籤（含圖示與文字） */
.item {
  position: relative;
  background: var(--mat-sys-surface-container-low);
  border: 1px solid transparent;
  border-left: 6px solid var(--mat-sys-outline-variant);
  border-radius: var(--mat-sys-corner-large);
  padding: var(--cc-space-md);
  cursor: pointer;
  scroll-margin-top: var(--cc-space-md);
  transition:
    background-color var(--cc-motion-short) var(--cc-motion-easing),
    border-color var(--cc-motion-short) var(--cc-motion-easing),
    box-shadow var(--cc-motion-short) var(--cc-motion-easing);
}

.item.high {
  border-left-color: var(--mat-sys-error);
}

.item.medium,
.item.hint {
  border-left-color: var(--cc-warning);
}

.item:hover {
  background: var(--mat-sys-surface-container);
  box-shadow: var(--cc-shadow-sm);
}

.item:focus-visible {
  outline: 3px solid var(--mat-sys-primary);
  outline-offset: 2px;
}

.item.active {
  background: var(--mat-sys-surface-container-lowest);
  border-color: var(--mat-sys-primary);
  box-shadow: 0 0 0 1px var(--mat-sys-primary), var(--cc-shadow-md);
}

.head {
  display: flex;
  align-items: center;
  gap: var(--cc-space-sm);
  flex-wrap: wrap;
}

.matched {
  font: var(--mat-sys-title-medium);
  font-family: var(--mat-sys-body-large-font);
  overflow-wrap: anywhere;
}

.detector {
  margin-left: auto;
  color: var(--mat-sys-on-surface-variant);
}

.source {
  padding: 2px var(--cc-space-sm);
  border-radius: var(--mat-sys-corner-full);
  background: var(--mat-sys-secondary-container);
  color: var(--mat-sys-on-secondary-container);
}

dl {
  display: grid;
  grid-template-columns: auto 1fr;
  gap: var(--cc-space-xs) var(--cc-space-md);
  margin: var(--cc-space-md) 0 var(--cc-space-sm);
}

dt {
  color: var(--mat-sys-on-surface-variant);
}

dd {
  margin: 0;
  overflow-wrap: anywhere;
}

/* 手機：卡片很窄，標籤和內容改成上下排，內容才不會擠成一行三四個字 */
@media (max-width: 599px) {
  dl {
    grid-template-columns: 1fr;
    gap: 0;
  }

  dd + dt {
    margin-top: var(--cc-space-sm);
  }
}

/* 改寫建議：和問題描述分開，一眼看到「該怎麼改」 */
.suggestion {
  margin: var(--cc-space-sm) 0;
  padding: var(--cc-space-sm) var(--cc-space-md);
  border-radius: var(--mat-sys-corner-small);
  background: var(--mat-sys-primary-container);
  color: var(--mat-sys-on-primary-container);

  p {
    margin: var(--cc-space-xs) 0 0;
    overflow-wrap: anywhere;
  }
}

.suggestion-label {
  display: inline-flex;
  align-items: center;
  gap: var(--cc-space-xs);
  font: var(--mat-sys-label-large);
  font-weight: 700;
  font-size: 1rem;
}

.actions {
  margin-top: var(--cc-space-sm);
}

.empty {
  display: grid;
  justify-items: start;
  gap: var(--cc-space-sm);
  padding: var(--cc-space-md);
  border-radius: var(--mat-sys-corner-large);
  background: var(--cc-success-container);
  color: var(--cc-on-success-container);

  p {
    margin: 0;
  }
}

.examples {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: var(--cc-space-sm);
  margin-top: var(--cc-space-sm);
  color: var(--mat-sys-on-surface-variant);
}""", "scss", path="src/app/features/copies/finding-list/finding-list.component.scss") +
     points(
        "編輯器與審核頁（第 16 章）共用，<code>readonly</code> 時不顯示按鈕。",
        "每筆的 id 是 <code>finding-31</code> 這種格式，點標色片段時用它捲動到對應說明。",
        "整張卡片可以用滑鼠點，也可以用 <kbd>Tab</kbd> 移到卡片後按 <kbd>Enter</kbd>／空白鍵；判斷 <code>$event.target === $event.currentTarget</code> 是為了不攔截卡片裡按鈕自己的按鍵。",
        "卡片左側的色條依風險等級（<code>.high</code>、<code>.medium</code>、<code>.hint</code>）變色；改寫建議用燈泡圖示的小區塊，和法規說明分開。")),

    ("new", "新增文案（生成／匯入）", shot("copy-import.png", "匯入現成文案") +
     WP.f(f"{A}/features/copies/copy-new/copy-new.component.ts", "typescript") +
     WP.f(f"{A}/features/copies/copy-new/copy-new.component.html", "xml") +
     WP.f(f"{A}/features/copies/copy-new/copy-new.component.scss", "scss") +
     points(
        "生成可能要 15 秒：顯示進度條與已等待秒數；取消就是 <code>unsubscribe()</code>。",
        "上傳 .txt 用瀏覽器內建的 <code>FileReader</code> 讀成文字。",
        "<code>@if … as</code> 只能寫在第一個 <code>@if</code>，不能寫在 <code>@else if</code>。",
        "商品載入失敗時分兩種：404 或網址的 id 不是有效數字 → 「找不到這個商品」；其他錯誤 → 「無法載入」加「重新載入」。生成失敗時在按鈕旁顯示原因，使用者知道可以再試一次。",
        "生成與匯入兩個分頁加上 <code>cc-compact-tabs</code>，手機上兩個分頁標籤才放得下（樣式寫在全域，見下方 <code>styles.scss</code>）。") +
     code("""
/* 分頁標籤在手機上縮小左右留白，兩個分頁才放得下，不會出現左右箭頭把第二個分頁藏起來。
 * 標籤是 mat-tab-group 自己畫的，元件的 scss 管不到，所以寫在全域，用 .cc-compact-tabs 限定範圍 */
@media (max-width: 599px) {
  .cc-compact-tabs .mat-mdc-tab.mdc-tab {
    min-width: 0;
    padding-inline: var(--cc-space-sm);
  }
}""", "scss", path="src/styles.scss（在最後加入）")),

    ("editor", "文案編輯器", code("""import { HttpErrorResponse } from '@angular/common/http';
import { Component, Injector, OnInit, afterNextRender, computed, inject, input, signal } from '@angular/core';
import { FormArray, FormBuilder, FormControl, ReactiveFormsModule, Validators } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatIconModule } from '@angular/material/icon';
import { MatInputModule } from '@angular/material/input';
import { MatProgressBarModule } from '@angular/material/progress-bar';
import { RouterLink } from '@angular/router';

import { CopyService } from '../../../core/api/copy.service';
import { CopyContent, CopyDetail, Finding } from '../../../core/api/models';
import { NotificationService } from '../../../core/notify/notification.service';
import { DisclaimerComponent } from '../../../shared/disclaimer/disclaimer.component';
import { HighlightedTextComponent } from '../../../shared/highlighted-text/highlighted-text.component';
import { RiskBadgeComponent } from '../../../shared/risk-badge/risk-badge.component';
import { StatusBadgeComponent } from '../../../shared/status-badge/status-badge.component';
import { applyReplacement, extractReplacement, locateFinding } from '../copy-text';
import { FindingListComponent } from '../finding-list/finding-list.component';

/**
 * 文案編輯器（/copies/:id），前端最核心的頁面（前端 SPEC 4.4）。
 * 左欄：狀態、檢核摘要、標色檢視（或編輯表單）；右欄：檢核結果清單。
 */
@Component({
  selector: 'cc-copy-editor',
  imports: [
    ReactiveFormsModule,
    RouterLink,
    MatButtonModule,
    MatFormFieldModule,
    MatInputModule,
    MatIconModule,
    MatProgressBarModule,
    HighlightedTextComponent,
    FindingListComponent,
    StatusBadgeComponent,
    RiskBadgeComponent,
    DisclaimerComponent,
  ],
  templateUrl: './copy-editor.component.html',
  styleUrl: './copy-editor.component.scss',
})
export class CopyEditorComponent implements OnInit {
  private readonly fb = inject(FormBuilder).nonNullable;
  private readonly copyService = inject(CopyService);
  private readonly notify = inject(NotificationService);
  private readonly injector = inject(Injector);

  readonly id = input.required<string>();

  readonly copy = signal<CopyDetail | null>(null);
  readonly activeFindingId = signal<number | null>(null);
  readonly editing = signal(false);
  /** 按「修改這裡」正在改的 finding；右欄會在它底下顯示例句按鈕 */
  readonly editingFindingId = signal<number | null>(null);
  /** 正在改的欄位：0 = 標題、1～n = 賣點、最後一個 = 描述 */
  private editField: number | null = null;
  readonly busy = signal(false);
  /** 第一次載入失敗（API 錯誤）：顯示錯誤畫面與「重新載入」 */
  readonly loadFailed = signal(false);
  /** 載入失敗的原因是 404（文案不存在）：錯誤畫面改說「找不到」，不提供重新載入 */
  readonly notFound = signal(false);

  readonly findings = computed(() => this.copy()?.check?.findings ?? []);
  /** 可以新增版本的狀態 */
  readonly editable = computed(() => ['DRAFT', 'CHECKED', 'REJECTED'].includes(this.copy()?.status ?? ''));
  /** 退回時顯示最新一筆審核紀錄的理由 */
  readonly rejectReason = computed(() => {
    const copy = this.copy();
    return copy?.status === 'REJECTED' ? (copy.reviewLogs[0]?.comment ?? null) : null;
  });

  readonly form = this.fb.group({
    title: ['', [Validators.required, Validators.maxLength(100)]],
    bullets: this.fb.array([0, 1, 2].map(() => this.fb.control('', [Validators.required, Validators.maxLength(100)]))),
    description: ['', Validators.required],
  });

  get bullets(): FormArray<FormControl<string>> {
    return this.form.controls.bullets;
  }

  ngOnInit(): void {
    this.load();
  }

  load(): void {
    this.loadFailed.set(false);
    this.copyService.get(Number(this.id())).subscribe({
      next: (copy) => this.copy.set(copy),
      error: (error: HttpErrorResponse) => {
        this.notFound.set(error.status === 404);
        this.loadFailed.set(true);
      },
    });
  }

  /** 點標色片段：右欄捲動到對應的說明 */
  selectFinding(findingId: number): void {
    this.activeFindingId.set(findingId);
    document.getElementById('finding-' + findingId)?.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }

  /**
   * 打開編輯表單。「編輯」按鈕會跟著消失，焦點要移到標題欄，不然會掉回頁面最上方。
   * 「修改這裡」會自己把焦點放到命中的欄位，所以傳 false。
   */
  startEdit(focusTitle = true): void {
    const version = this.copy()!.currentVersion;
    // 匯入的文案賣點數量不一定是 3 點，依版本內容重建賣點欄位，setValue 才不會因為數量不同而出錯
    this.bullets.clear();
    version.bullets.forEach(() =>
      this.bullets.push(this.fb.control('', [Validators.required, Validators.maxLength(100)])),
    );
    this.form.setValue({ title: version.title, bullets: version.bullets, description: version.description });
    this.editing.set(true);
    if (focusTitle) {
      this.focusLater(() => document.getElementById('edit-title')?.focus());
    }
  }

  /** 取消或儲存後關閉表單：表單消失，焦點回到「編輯」按鈕 */
  stopEdit(): void {
    this.editing.set(false);
    this.editingFindingId.set(null);
    this.editField = null;
    this.focusLater(() => document.getElementById('edit-start')?.focus());
  }

  /**
   * 修改這裡：打開編輯表單，游標跳到命中的欄位並選取命中的文字，使用者直接打字就能覆蓋。
   * 已經在編輯時不重設表單，保留還沒儲存的修改。
   */
  editAt(finding: Finding): void {
    const version = this.copy()!.currentVersion;
    if (!this.editing()) {
      this.startEdit(false);
    }
    const range = locateFinding(version, finding);
    this.activeFindingId.set(finding.id);
    this.editingFindingId.set(finding.id);
    this.editField = range ? range.field : 0;

    // 等 Angular 把表單畫出來，才找得到輸入框
    this.focusLater(() => {
      const element = this.fieldElement(this.editField!);
      if (!element) {
        return;
      }
      // 欄位還沒改過就用後端算好的位置；改過了就用文字重新找
      const original = [version.title, ...version.bullets, version.description][this.editField!];
      let start = range && element.value === original ? range.start : element.value.indexOf(finding.matchedText);
      let end = start + finding.matchedText.length;
      if (start < 0) {
        start = end = element.value.length; // 找不到（已經改掉了）：游標放在最後
      }
      element.focus();
      element.setSelectionRange(start, end);
    });
  }

  /** 點例句按鈕：用例句換掉目前選取的文字，再選取例句，想換另一個例句時可以直接再點 */
  useExample(example: string): void {
    if (this.editField === null) {
      return;
    }
    const element = this.fieldElement(this.editField);
    const control = this.fieldControl(this.editField);
    const value = control.value;
    const start = element?.selectionStart ?? value.length;
    const end = element?.selectionEnd ?? value.length;
    control.setValue(value.slice(0, start) + example + value.slice(end));
    setTimeout(() => {
      element?.focus();
      element?.setSelectionRange(start, start + example.length);
    });
  }

  saveVersion(): void {
    if (this.form.invalid) {
      this.form.markAllAsTouched();
      // 焦點移到第一個有錯的欄位，鍵盤與螢幕閱讀器使用者才知道要改哪裡
      this.focusLater(() =>
        document.querySelector<HTMLElement>('cc-copy-editor .edit-form .ng-invalid:is(input, textarea)')?.focus(),
      );
      return;
    }
    this.submitVersion(this.form.getRawValue(), '已儲存新版本並重新檢核');
  }

  recheck(): void {
    this.run(this.copyService.check(Number(this.id())), '檢核完成');
  }

  /** 採用建議：把該片段換成建議文字，存成新版本（後端會自動重新檢核） */
  adoptSuggestion(finding: Finding): void {
    const replacement = extractReplacement(finding.suggestion);
    const content = replacement ? applyReplacement(this.copy()!.currentVersion, finding, replacement) : null;
    if (!content) {
      this.editAt(finding); // 跨欄位無法自動替換，改成手動修改
      return;
    }
    this.submitVersion(content, `已把「${finding.matchedText}」改為「${replacement}」並重新檢核`);
  }

  private submitVersion(content: CopyContent, message: string): void {
    this.run(this.copyService.addVersion(Number(this.id()), content), message, () => this.stopEdit());
  }

  /**
   * 等畫面更新完再執行（例如移焦點）。不用 setTimeout：app 開了 eventCoalescing，
   * setTimeout 執行時新元素可能還沒畫出來。
   */
  private focusLater(callback: () => void): void {
    afterNextRender(callback, { injector: this.injector });
  }

  /** 欄位編號對應的表單控制項 */
  private fieldControl(field: number): FormControl<string> {
    if (field === 0) {
      return this.form.controls.title;
    }
    if (field === this.bullets.length + 1) {
      return this.form.controls.description;
    }
    return this.bullets.at(field - 1);
  }

  /** 欄位編號對應的輸入框（id 寫在 html 樣板裡） */
  private fieldElement(field: number): HTMLInputElement | HTMLTextAreaElement | null {
    let id = 'edit-bullet-' + (field - 1);
    if (field === 0) {
      id = 'edit-title';
    } else if (field === this.bullets.length + 1) {
      id = 'edit-description';
    }
    return document.getElementById(id) as HTMLInputElement | HTMLTextAreaElement | null;
  }

  /** 執行會改變文案的動作：期間按鈕停用，成功後更新畫面；狀態衝突時重新載入 */
  private run(action: ReturnType<CopyService['get']>, message: string, onSuccess?: () => void): void {
    this.busy.set(true);
    action.subscribe({
      next: (copy) => {
        this.copy.set(copy);
        this.activeFindingId.set(null);
        this.busy.set(false);
        onSuccess?.();
        this.notify.info(message);
      },
      error: () => {
        this.busy.set(false);
        this.load(); // INVALID_STATE 或 LLM 失敗時，重新載入最新狀態
      },
    });
  }
}""", "typescript", path="src/app/features/copies/copy-editor/copy-editor.component.ts") +
     code("""<!-- 呼叫 API（檢核、儲存…）期間：頂端進度條＋按鈕停用，防止重複送出 -->
<div class="busy-slot">
  @if (busy()) {
    <mat-progress-bar mode="indeterminate" aria-label="處理中" />
  }
</div>
<p class="cc-visually-hidden" role="status" aria-live="polite">{{ busy() ? '處理中，請稍候…' : '' }}</p>

@if (copy(); as c) {
  <header class="page-head">
    <div class="cc-page-header">
      <h1>{{ c.productName }}</h1>
      <a mat-stroked-button [routerLink]="['/copies', c.id, 'versions']">
        <mat-icon aria-hidden="true">history</mat-icon>
        版本紀錄
      </a>
    </div>
    <div class="meta">
      <cc-status-badge [status]="c.status" />
      <span>第 {{ c.currentVersion.versionNo }} 版</span>
      <span aria-hidden="true">·</span>
      <span>{{ c.source === 'GENERATED' ? 'AI 生成' : '匯入' }}</span>
    </div>
  </header>

  @if (rejectReason(); as reason) {
    <div class="banner reject" role="alert">
      <mat-icon aria-hidden="true">undo</mat-icon>
      <div>
        <strong>主管退回：</strong>{{ reason }}
        <p>請修改後儲存新版本，再重新送審。</p>
      </div>
    </div>
  }

  <!-- 原文與檢核結果並排：容器夠寬時左右兩欄，窄時上下排列（用容器寬度判斷，不受側邊選單影響） -->
  <div class="layout">
    <div class="columns">
      <section class="panel" aria-labelledby="original-title">
        <div class="panel-head">
          <h2 id="original-title">原文</h2>
          @if (c.check; as check) {
            <div class="summary" role="group" aria-label="檢核摘要">
              @if (check.summary.high + check.summary.medium + check.summary.hint === 0) {
                <cc-risk-badge level="PASS" />
              } @else {
                <cc-risk-badge level="HIGH" [count]="check.summary.high" />
                <cc-risk-badge level="MEDIUM" [count]="check.summary.medium" />
                <cc-risk-badge level="HINT" [count]="check.summary.hint" />
              }
            </div>
          }
        </div>

        @if (editing()) {
          <form class="edit-form" [formGroup]="form" (ngSubmit)="saveVersion()">
            <mat-form-field appearance="outline">
              <mat-label>標題</mat-label>
              <input matInput id="edit-title" formControlName="title" />
              <mat-hint align="end">{{ form.controls.title.value.length }} / 100</mat-hint>
              @if (form.controls.title.hasError('required')) {
                <mat-error>請輸入標題</mat-error>
              } @else if (form.controls.title.hasError('maxlength')) {
                <mat-error>標題最多 100 字</mat-error>
              }
            </mat-form-field>
            @for (bullet of bullets.controls; track $index; let i = $index) {
              <mat-form-field appearance="outline">
                <mat-label>賣點 {{ i + 1 }}</mat-label>
                <input matInput [id]="'edit-bullet-' + i" [formControl]="bullet" />
                <mat-hint align="end">{{ bullet.value.length }} / 100</mat-hint>
                @if (bullet.hasError('required')) {
                  <mat-error>賣點不可空白</mat-error>
                } @else if (bullet.hasError('maxlength')) {
                  <mat-error>每點最多 100 字</mat-error>
                }
              </mat-form-field>
            }
            <mat-form-field appearance="outline">
              <mat-label>描述</mat-label>
              <textarea matInput id="edit-description" formControlName="description" rows="8"></textarea>
              @if (form.controls.description.hasError('required')) {
                <mat-error>請輸入描述</mat-error>
              }
            </mat-form-field>
            <div class="cc-actions">
              <button mat-flat-button type="submit" [disabled]="busy()">
                <mat-icon aria-hidden="true">save</mat-icon>
                {{ busy() ? '儲存並檢核中…' : '儲存新版本' }}
              </button>
              <button mat-button type="button" (click)="stopEdit()" [disabled]="busy()">取消</button>
            </div>
          </form>
        } @else {
          <div class="text-box">
            <cc-highlighted-text
              [text]="c.currentVersion.fullText"
              [findings]="findings()"
              [activeFindingId]="activeFindingId()"
              (findingClick)="selectFinding($event)" />
          </div>
          @if (findings().length > 0) {
            <p class="tip legend">
              <mat-icon aria-hidden="true">touch_app</mat-icon>
              <span>標色字句可以點選或用 Tab 鍵移動，會顯示違反的法規與原因，並在檢核結果中定位說明。</span>
            </p>
          }
          @if (editable()) {
            <button mat-stroked-button type="button" id="edit-start" (click)="startEdit()" [disabled]="busy()">
              <mat-icon aria-hidden="true">edit</mat-icon>
              編輯
            </button>
          }
        }
      </section>

      <section class="panel results" aria-labelledby="results-title">
        <div class="panel-head">
          <h2 id="results-title">檢核結果與建議</h2>
        </div>
        @if (c.check) {
          <cc-finding-list
            [findings]="findings()"
            [activeFindingId]="activeFindingId()"
            [readonly]="!editable()"
            [busy]="busy()"
            [editing]="editing()"
            [editingFindingId]="editingFindingId()"
            (selectFinding)="selectFinding($event)"
            (adopt)="adoptSuggestion($event)"
            (editAt)="editAt($event)"
            (useExample)="useExample($event)" />
        } @else {
          <!-- 空狀態：這個版本還沒有檢核紀錄 -->
          <div class="cc-state">
            <mat-icon class="cc-state-icon" aria-hidden="true">pending_actions</mat-icon>
            <p class="cc-state-title">這個版本還沒完成檢核</p>
            <p class="tip">按下方「重新檢核」，系統會比對法規規則並由 AI 判斷，通常 15 秒內完成。</p>
          </div>
        }
      </section>
    </div>
  </div>

  <div class="action-bar">
    @if (c.status === 'DRAFT') {
      <button mat-flat-button type="button" (click)="recheck()" [disabled]="busy()">
        <mat-icon aria-hidden="true">fact_check</mat-icon>
        {{ busy() ? '檢核中…' : '重新檢核' }}
      </button>
    }
  </div>

  <cc-disclaimer />
} @else if (loadFailed()) {
  <!-- 錯誤狀態：文案不存在（404）或其他 API 失敗 -->
  <div class="cc-state cc-state--error" role="alert">
    @if (notFound()) {
      <mat-icon class="cc-state-icon" aria-hidden="true">search_off</mat-icon>
      <h1 class="cc-state-title">找不到這份文案</h1>
      <p class="tip">這份文案可能已被刪除，或網址有誤。</p>
      <div class="cc-actions">
        <a mat-flat-button routerLink="/copies">回我的文案</a>
      </div>
    } @else {
      <mat-icon class="cc-state-icon" aria-hidden="true">cloud_off</mat-icon>
      <h1 class="cc-state-title">無法載入這份文案</h1>
      <p class="tip">可能是網路不穩或伺服器暫時沒有回應，請稍後再試。</p>
      <div class="cc-actions">
        <button mat-flat-button type="button" (click)="load()">
          <mat-icon aria-hidden="true">refresh</mat-icon>
          重新載入
        </button>
        <a mat-button routerLink="/copies">回我的文案</a>
      </div>
    }
  </div>
} @else {
  <!-- 載入中：骨架畫面，保留版面位置 -->
  <div class="skeleton" role="status" aria-label="文案載入中">
    <div class="cc-bone bone-title"></div>
    <div class="cc-bone bone-line"></div>
    <div class="skeleton-columns">
      <div class="cc-bone bone-block"></div>
      <div class="cc-bone bone-block"></div>
    </div>
  </div>
}""", "xml", path="src/app/features/copies/copy-editor/copy-editor.component.html") +
     code("""/* 頂端進度條：固定佔 4px 高度，出現時版面不跳動 */
.busy-slot {
  position: sticky;
  top: 0;
  z-index: 1;
  height: 4px;
  margin-bottom: var(--cc-space-sm);
}

.page-head {
  margin-bottom: var(--cc-space-lg);

  .cc-page-header {
    margin-bottom: var(--cc-space-sm);
  }
}

.meta {
  display: flex;
  gap: var(--cc-space-sm) var(--cc-space-md);
  align-items: center;
  flex-wrap: wrap;
  color: var(--mat-sys-on-surface-variant);
}

/* 提示條：圖示＋文字 */
.banner {
  display: flex;
  gap: var(--cc-space-sm);
  align-items: flex-start;
  padding: var(--cc-space-md);
  border-radius: var(--mat-sys-corner-large);
  margin-bottom: var(--cc-space-lg);

  p {
    margin: var(--cc-space-xs) 0 0;
  }

  mat-icon {
    flex: none;
  }
}

.banner.reject {
  background: var(--mat-sys-error-container);
  color: var(--mat-sys-on-error-container);
  border: 1px solid var(--mat-sys-error);
}

/* 左右兩欄：容器寬度 ≥ 760px 時並排（桌機），否則上下排列（手機、平板直向） */
.layout {
  container-type: inline-size;
}

.columns {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: var(--cc-space-lg);
  align-items: start;
}

@container (min-width: 760px) {
  .columns {
    grid-template-columns: minmax(0, 3fr) minmax(0, 2fr);
  }

  /* 右欄跟著捲動，長文案時結果清單一直在視線內 */
  .results {
    position: sticky;
    /* 捲動容器是工具列下方的內容區，所以只留一點間距 */
    top: var(--cc-space-md);
    max-height: calc(100vh - var(--cc-header-height) - var(--cc-space-xl));
    overflow-y: auto;
  }
}

/* 兩欄都是白色卡片＋柔和陰影 */
.panel {
  background: var(--mat-sys-surface-container-lowest);
  border-radius: var(--mat-sys-corner-extra-large);
  box-shadow: var(--cc-shadow-md);
  padding: var(--cc-space-lg);
}

.panel-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: var(--cc-space-sm);
  margin-bottom: var(--cc-space-md);

  h2 {
    margin: 0;
  }
}

.summary {
  display: flex;
  gap: var(--cc-space-sm);
  flex-wrap: wrap;
}

.text-box {
  background: var(--mat-sys-surface-container-low);
  border-radius: var(--mat-sys-corner-large);
  padding: var(--cc-space-md) var(--cc-space-lg);
  margin-bottom: var(--cc-space-sm);
}

.legend {
  display: flex;
  gap: var(--cc-space-sm);
  align-items: flex-start;

  mat-icon {
    flex: none;
  }
}

.edit-form {
  display: flex;
  flex-direction: column;
  gap: var(--cc-space-xs);
}

.tip {
  color: var(--mat-sys-on-surface-variant);
}

/* 下方操作列 */
.action-bar {
  display: flex;
  flex-wrap: wrap;
  gap: var(--cc-space-sm) var(--cc-space-md);
  align-items: center;
  margin-top: var(--cc-space-lg);
  padding: var(--cc-space-md) var(--cc-space-lg);
  border-radius: var(--mat-sys-corner-extra-large);
  background: var(--mat-sys-surface-container-lowest);
  box-shadow: var(--cc-shadow-md);

  p {
    margin: 0;
  }
}

/* 載入骨架的排列（骨架本身 .cc-bone 在 styles.scss） */
.skeleton {
  display: grid;
  gap: var(--cc-space-md);
}

.skeleton-columns {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: var(--cc-space-lg);
}

.bone-title {
  height: 36px;
  width: min(360px, 70%);
}

.bone-line {
  height: 20px;
  width: min(240px, 50%);
}

.bone-block {
  height: 320px;
}

/* 手機：卡片和文字框的左右留白縮小，原文一行才放得下十個字以上 */
@media (max-width: 599px) {
  .panel {
    padding: var(--cc-space-md);
  }

  .text-box,
  .action-bar {
    padding-inline: var(--cc-space-md);
  }
}""", "scss", path="src/app/features/copies/copy-editor/copy-editor.component.scss") +
     points(
        "標色一律用後端的 <code>currentVersion.fullText</code>，不要在前端自己組字串（CLAUDE.md 的規定）。",
        "採用建議 → 產生新內容 → 呼叫「新增版本」，後端會自動重新檢核。",
        "建議是說明（例如「改為描述風味，例如「清爽好入口」」）時改成「修改這裡」：打開表單、用 <code>setSelectionRange</code> 選取命中文字，使用者直接打字覆蓋；建議裡的「」例句變成按鈕，點了只改表單，按「儲存新版本」才送出。",
        "開表單時要等 Angular 把輸入框畫出來，才找得到元素。這裡用 <code>afterNextRender()</code>（包成 <code>focusLater()</code>）：它在下一次畫面更新完成後才執行。不用 <code>setTimeout</code>，因為 app 開了 <code>eventCoalescing</code>，<code>setTimeout</code> 執行時新元素可能還沒畫出來。",
        "焦點管理：按「編輯」後焦點移到標題欄，取消或儲存後回到「編輯」按鈕，儲存時有錯就移到第一個有錯的欄位。按鈕消失時如果不移焦點，鍵盤使用者會被丟回頁面最上方。",
        "匯入的文案賣點不一定是 3 點，<code>startEdit</code> 先依版本內容重建賣點欄位，再 <code>setValue</code>。",
        "左右兩欄用 CSS Grid 加上容器查詢（<code>@container (min-width: 760px)</code>）：依內容區的寬度判斷要並排還是上下排列，不受側邊選單寬度影響。",
        "呼叫 API 期間頂端顯示細進度條（固定佔 4px，出現時版面不跳動），並用 <code>aria-live</code> 的隱藏文字告訴螢幕閱讀器「處理中」。",
        "文案載入中顯示骨架；載入失敗時，404 顯示「找不到這份文案」，其他錯誤顯示「重新載入」。<code>CopyService.get()</code> 帶了 <code>SILENT_NOT_FOUND</code>，所以 404 不會再多跳一次提示。")),

    ("list", "我的文案", WP.f(f"{A}/features/copies/copy-list/copy-list.component.ts", "typescript") +
     WP.f(f"{A}/features/copies/copy-list/copy-list.component.html", "xml") +
     WP.f(f"{A}/features/copies/copy-list/copy-list.component.scss", "scss") +
     code("""import { Routes } from '@angular/router';

import { authGuard, homeRedirectGuard, roleGuard } from './core/auth/auth.guards';
import { LayoutComponent } from './core/layout/layout.component';

/**
 * 路由（前端 SPEC 第 3 節）。
 * 登入頁在外框之外；其他頁面都在 LayoutComponent 底下，先經過 authGuard 確認已登入，
 * 再用 roleGuard 檢查角色。
 */
export const routes: Routes = [
  {
    path: 'login',
    loadComponent: () => import('./features/auth/login/login.component').then((m) => m.LoginComponent),
    title: '登入',
  },
  {
    path: '',
    component: LayoutComponent,
    canActivate: [authGuard],
    children: [
      {
        // 首頁依角色導向：BUYER、ADMIN → 我的文案；REVIEWER → 待審核
        path: '',
        pathMatch: 'full',
        canActivate: [homeRedirectGuard],
        children: [],
      },
      {
        path: 'products',
        canActivate: [roleGuard(['BUYER', 'ADMIN'])],
        loadComponent: () =>
          import('./features/products/product-list/product-list.component').then((m) => m.ProductListComponent),
        title: '商品',
      },
      {
        path: 'products/new',
        canActivate: [roleGuard(['BUYER', 'ADMIN'])],
        loadComponent: () =>
          import('./features/products/product-form/product-form.component').then((m) => m.ProductFormComponent),
        title: '新增商品',
      },
      {
        path: 'products/:id/edit',
        canActivate: [roleGuard(['BUYER', 'ADMIN'])],
        loadComponent: () =>
          import('./features/products/product-form/product-form.component').then((m) => m.ProductFormComponent),
        title: '編輯商品',
      },
      {
        path: 'copies',
        canActivate: [roleGuard(['BUYER', 'ADMIN'])],
        loadComponent: () => import('./features/copies/copy-list/copy-list.component').then((m) => m.CopyListComponent),
        title: '我的文案',
      },
      {
        path: 'copies/new',
        canActivate: [roleGuard(['BUYER', 'ADMIN'])],
        loadComponent: () => import('./features/copies/copy-new/copy-new.component').then((m) => m.CopyNewComponent),
        title: '新增文案',
      },
      {
        path: 'copies/:id',
        canActivate: [roleGuard(['BUYER', 'ADMIN'])],
        loadComponent: () =>
          import('./features/copies/copy-editor/copy-editor.component').then((m) => m.CopyEditorComponent),
        title: '文案編輯器',
      },
      {
        path: 'admin/categories',
        canActivate: [roleGuard(['ADMIN'])],
        loadComponent: () =>
          import('./features/admin/category-list/category-list.component').then((m) => m.CategoryListComponent),
        title: '品類維護',
      },
      {
        path: 'forbidden',
        loadComponent: () => import('./features/forbidden/forbidden.component').then((m) => m.ForbiddenComponent),
        title: '無權限',
      },
      {
        // 其他網址：顯示「找不到頁面」（放最後，前面的路由都沒對到才會到這裡）
        path: '**',
        loadComponent: () => import('./features/not-found/not-found.component').then((m) => m.NotFoundComponent),
        title: '找不到頁面',
      },
    ],
  },
];""", "typescript", path="src/app/app.routes.ts（修改）")),

    ("test", "測試", WP.f(f"{A}/features/copies/copy-new/copy-new.component.spec.ts", "typescript") +
     code(r"""import { ComponentFixture, TestBed, fakeAsync, tick } from '@angular/core/testing';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { provideRouter } from '@angular/router';
import { of } from 'rxjs';

import { CopyService } from '../../../core/api/copy.service';
import { CopyDetail } from '../../../core/api/models';
import { NotificationService } from '../../../core/notify/notification.service';
import { CopyEditorComponent } from './copy-editor.component';

const detail: CopyDetail = {
  id: 7,
  productId: 1,
  productName: '冷泡烏龍茶包',
  source: 'IMPORTED',
  status: 'CHECKED',
  currentVersion: {
    versionNo: 1,
    title: '冷泡烏龍',
    bullets: ['清香', '回甘', '方便'],
    description: '增強免疫力的好茶',
    fullText: '冷泡烏龍\n清香\n回甘\n方便\n增強免疫力的好茶',
    createdAt: '',
  },
  check: {
    summary: { high: 0, medium: 1, hint: 0 },
    submittable: true,
    findings: [
      {
        id: 31,
        matchedText: '增強免疫力',
        start: 14,
        end: 19,
        riskLevel: 'MEDIUM',
        detector: 'RULE',
        legalBasis: '準則第 4 條',
        reason: '易生誤解',
        suggestion: '改為「營養補給」',
      },
    ],
  },
  reviewLogs: [],
};

describe('CopyEditorComponent', () => {
  let fixture: ComponentFixture<CopyEditorComponent>;
  let copySpy: jasmine.SpyObj<CopyService>;

  beforeEach(async () => {
    copySpy = jasmine.createSpyObj<CopyService>('CopyService', ['get', 'addVersion', 'check']);
    copySpy.get.and.returnValue(of(detail));
    await TestBed.configureTestingModule({
      imports: [CopyEditorComponent],
      providers: [
        provideRouter([]),
        provideNoopAnimations(),
        { provide: CopyService, useValue: copySpy },
        { provide: NotificationService, useValue: jasmine.createSpyObj('NotificationService', ['info', 'error']) },
      ],
    }).compileComponents();
    fixture = TestBed.createComponent(CopyEditorComponent);
    fixture.componentRef.setInput('id', '7');
    fixture.detectChanges();
  });

  it('用後端的 fullText 與 findings 標色', () => {
    const risk: HTMLElement = fixture.nativeElement.querySelector('cc-highlighted-text .risk');
    expect(risk.textContent).toBe('增強免疫力');
  });

  it('採用建議：替換片段後呼叫新增版本', () => {
    copySpy.addVersion.and.returnValue(of(detail));
    fixture.componentInstance.adoptSuggestion(detail.check!.findings[0]);

    expect(copySpy.addVersion).toHaveBeenCalledWith(7, {
      title: '冷泡烏龍',
      bullets: ['清香', '回甘', '方便'],
      description: '營養補給的好茶',
    });
  });

  it('修改這裡：打開編輯表單並選取命中的文字', fakeAsync(() => {
    fixture.componentInstance.editAt(detail.check!.findings[0]);
    fixture.detectChanges();
    tick();

    const textarea: HTMLTextAreaElement = fixture.nativeElement.querySelector('#edit-description');
    expect(document.activeElement).toBe(textarea);
    expect(textarea.value.slice(textarea.selectionStart, textarea.selectionEnd)).toBe('增強免疫力');
  }));

  it('套用例句：換掉選取的文字，還沒存成新版本', fakeAsync(() => {
    fixture.componentInstance.editAt(detail.check!.findings[0]);
    fixture.detectChanges();
    tick();

    fixture.componentInstance.useExample('營養補給');
    tick();
    expect(fixture.componentInstance.form.controls.description.value).toBe('營養補給的好茶');
    expect(copySpy.addVersion).not.toHaveBeenCalled();
  }));

  it('賣點不是 3 點時也能進入編輯', () => {
    fixture.componentInstance.copy.set({
      ...detail,
      currentVersion: { ...detail.currentVersion, bullets: ['清香', '回甘', '方便', '好喝'] },
    });
    fixture.componentInstance.startEdit();
    expect(fixture.componentInstance.bullets.length).toBe(4);
  });

  it('退回時在頁面頂端顯示最新一筆退回理由', () => {
    fixture.componentInstance.copy.set({
      ...detail,
      status: 'REJECTED',
      reviewLogs: [{ id: 1, reviewerName: '主管', action: 'REJECT', comment: '語氣太誇張', createdAt: '' }],
    });
    fixture.detectChanges();
    expect(fixture.nativeElement.querySelector('.banner.reject').textContent).toContain('語氣太誇張');
  });
});""", "typescript", path="src/app/features/copies/copy-editor/copy-editor.component.spec.ts") +
     term("npm test -- --watch=false") +
     check("<p>全部通過。</p>")),

    ("run", "試試看", check("""<p>buyer 登入 → 商品 → 新增文案 → 匯入現成文案，描述寫「每天一杯控制血壓，增強免疫力」。匯入後：</p>
<ul class="plain">
<li>「控制血壓」紅底實線、「增強免疫力」琥珀底虛線，滑鼠移上去會顯示法規說明，點一下右邊會定位到說明。</li>
<li>按「增強免疫力」的「採用建議」→ 變成第 2 版，文字換成「營養補給」。</li><li>找一筆說明型建議按「修改這裡」→ 表單打開且命中文字已選取；點例句按鈕 → 文字被換掉，按「儲存新版本」才產生新版本。</li>
<li>按「編輯」改掉「控制血壓」→ 儲存新版本後高風險變成 0。</li>
</ul>""") +
     trouble("生成時出現「AI 回應異常」或「尚未設定 LLM_BASE_URL」", "<p>後端 <code>.env</code> 的 LLM 設定沒填或不正確。沒有 LLM 時可以先用「匯入」練習。</p>")),

    ("commit", "提交到 Git", term("""git checkout -b feature/copy-editor
git add .
git commit -m "feat: 新增文案（生成與匯入）與文案編輯器"
git push -u origin feature/copy-editor""")),

]


# ───────────────────────── 第 14 章 版本紀錄 ─────────────────────────
W14 = Snap(WEB, "feat: 版本紀錄與並排比較")
CH14_GOAL = ("""<p class="lead">列出文案的所有版本與風險筆數，勾選兩個版本並排比較。</p>
""" +
     shot("versions.png", "版本紀錄（/copies/:id/versions）") +
     """
<div class="meta"><span><b>預計時間</b> 1 小時</span><span><b>對應 SPEC</b> 前端 4.5</span></div>""")

CH14 = [
    ("service", "型別與 service", W14.add(f"{A}/core/api/models.ts", "typescript", "在最後加入") +
     W14.add(f"{A}/core/api/copy.service.ts", "typescript")),

    ("component", "版本紀錄頁", WP.f(f"{A}/features/copies/copy-versions/copy-versions.component.ts", "typescript") +
     WP.f(f"{A}/features/copies/copy-versions/copy-versions.component.html", "xml") +
     WP.f(f"{A}/features/copies/copy-versions/copy-versions.component.scss", "scss") +
     points(
        "勾選的版本號存在 signal 陣列，<code>.slice(-2)</code> 保證最多兩個。",
        "<code>compared</code> 是 computed：勾選改變時並排內容自動更新。",
        "POC 只做並排，不做逐字差異。",
        "載入中、錯誤、空狀態和其他列表頁一樣，用骨架與共用的 <code>cc-state</code>；每個版本的檢核結果用第 10 章的風險標籤顯示數量。")),

    ("routes", "路由", code("""import { Routes } from '@angular/router';

import { authGuard, homeRedirectGuard, roleGuard } from './core/auth/auth.guards';
import { LayoutComponent } from './core/layout/layout.component';

/**
 * 路由（前端 SPEC 第 3 節）。
 * 登入頁在外框之外；其他頁面都在 LayoutComponent 底下，先經過 authGuard 確認已登入，
 * 再用 roleGuard 檢查角色。
 */
export const routes: Routes = [
  {
    path: 'login',
    loadComponent: () => import('./features/auth/login/login.component').then((m) => m.LoginComponent),
    title: '登入',
  },
  {
    path: '',
    component: LayoutComponent,
    canActivate: [authGuard],
    children: [
      {
        // 首頁依角色導向：BUYER、ADMIN → 我的文案；REVIEWER → 待審核
        path: '',
        pathMatch: 'full',
        canActivate: [homeRedirectGuard],
        children: [],
      },
      {
        path: 'products',
        canActivate: [roleGuard(['BUYER', 'ADMIN'])],
        loadComponent: () =>
          import('./features/products/product-list/product-list.component').then((m) => m.ProductListComponent),
        title: '商品',
      },
      {
        path: 'products/new',
        canActivate: [roleGuard(['BUYER', 'ADMIN'])],
        loadComponent: () =>
          import('./features/products/product-form/product-form.component').then((m) => m.ProductFormComponent),
        title: '新增商品',
      },
      {
        path: 'products/:id/edit',
        canActivate: [roleGuard(['BUYER', 'ADMIN'])],
        loadComponent: () =>
          import('./features/products/product-form/product-form.component').then((m) => m.ProductFormComponent),
        title: '編輯商品',
      },
      {
        path: 'copies',
        canActivate: [roleGuard(['BUYER', 'ADMIN'])],
        loadComponent: () => import('./features/copies/copy-list/copy-list.component').then((m) => m.CopyListComponent),
        title: '我的文案',
      },
      {
        path: 'copies/new',
        canActivate: [roleGuard(['BUYER', 'ADMIN'])],
        loadComponent: () => import('./features/copies/copy-new/copy-new.component').then((m) => m.CopyNewComponent),
        title: '新增文案',
      },
      {
        path: 'copies/:id',
        canActivate: [roleGuard(['BUYER', 'ADMIN'])],
        loadComponent: () =>
          import('./features/copies/copy-editor/copy-editor.component').then((m) => m.CopyEditorComponent),
        title: '文案編輯器',
      },
      {
        // 版本紀錄所有角色都能看（主管審核時也會參考）
        path: 'copies/:id/versions',
        loadComponent: () =>
          import('./features/copies/copy-versions/copy-versions.component').then((m) => m.CopyVersionsComponent),
        title: '版本紀錄',
      },
      {
        path: 'admin/categories',
        canActivate: [roleGuard(['ADMIN'])],
        loadComponent: () =>
          import('./features/admin/category-list/category-list.component').then((m) => m.CategoryListComponent),
        title: '品類維護',
      },
      {
        path: 'forbidden',
        loadComponent: () => import('./features/forbidden/forbidden.component').then((m) => m.ForbiddenComponent),
        title: '無權限',
      },
      {
        // 其他網址：顯示「找不到頁面」（放最後，前面的路由都沒對到才會到這裡）
        path: '**',
        loadComponent: () => import('./features/not-found/not-found.component').then((m) => m.NotFoundComponent),
        title: '找不到頁面',
      },
    ],
  },
];""", "typescript", path="src/app/app.routes.ts（修改）") +
     points(
        "版本紀錄所有角色都能看，主管審核時也會參考。")),

    ("test", "測試", W14.f(f"{A}/features/copies/copy-versions/copy-versions.component.spec.ts", "typescript") +
     term("npm test -- --watch=false") +
     check("<p>全部通過。</p>")),

    ("commit", "提交到 Git", term("""git checkout -b feature/versions
git add .
git commit -m "feat: 版本紀錄與並排比較"
git push -u origin feature/versions""")),

]


# ───────────────────────── 第 16 章 送審、匯出與審核頁 ─────────────────────────
W16 = Snap(WEB, "feat: 送審、匯出、待審清單與審核頁")
CH16_GOAL = ("""<p class="lead">文案編輯器加上「送審」與「匯出」；主管有待審清單與審核頁，可以核准或退回（理由必填）。</p>
""" +
     shot("review-reject.png", "審核頁：退回時必須填寫理由") +
     """
<div class="meta"><span><b>預計時間</b> 2 小時</span><span><b>先完成</b> 後端第 15 章</span><span><b>對應 SPEC</b> 前端 4.4 底部操作列、4.6</span></div>""")

CH16 = [
    ("service", "API", W16.add(f"{A}/core/api/models.ts", "typescript", "在最後加入") +
     W16.add(f"{A}/core/api/copy.service.ts", "typescript") +
     points(
        "匯出要帶 token，不能直接用 <code>&lt;a href&gt;</code>，所以用 <code>responseType: 'blob'</code> 取得檔案內容。")),

    ("editor", "編輯器的送審與匯出", code("""import { HttpErrorResponse } from '@angular/common/http';
import { Component, Injector, OnInit, afterNextRender, computed, inject, input, signal } from '@angular/core';
import { FormArray, FormBuilder, FormControl, ReactiveFormsModule, Validators } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatIconModule } from '@angular/material/icon';
import { MatInputModule } from '@angular/material/input';
import { MatMenuModule } from '@angular/material/menu';
import { MatProgressBarModule } from '@angular/material/progress-bar';
import { RouterLink } from '@angular/router';

import { CopyService } from '../../../core/api/copy.service';
import { CopyContent, CopyDetail, Finding } from '../../../core/api/models';
import { NotificationService } from '../../../core/notify/notification.service';
import { DisclaimerComponent } from '../../../shared/disclaimer/disclaimer.component';
import { HighlightedTextComponent } from '../../../shared/highlighted-text/highlighted-text.component';
import { RiskBadgeComponent } from '../../../shared/risk-badge/risk-badge.component';
import { StatusBadgeComponent } from '../../../shared/status-badge/status-badge.component';
import { applyReplacement, extractReplacement, locateFinding } from '../copy-text';
import { FindingListComponent } from '../finding-list/finding-list.component';

/**
 * 文案編輯器（/copies/:id），前端最核心的頁面（前端 SPEC 4.4）。
 * 左欄：狀態、檢核摘要、標色檢視（或編輯表單）；右欄：檢核結果清單。
 */
@Component({
  selector: 'cc-copy-editor',
  imports: [
    ReactiveFormsModule,
    RouterLink,
    MatButtonModule,
    MatFormFieldModule,
    MatInputModule,
    MatIconModule,
    MatMenuModule,
    MatProgressBarModule,
    HighlightedTextComponent,
    FindingListComponent,
    StatusBadgeComponent,
    RiskBadgeComponent,
    DisclaimerComponent,
  ],
  templateUrl: './copy-editor.component.html',
  styleUrl: './copy-editor.component.scss',
})
export class CopyEditorComponent implements OnInit {
  private readonly fb = inject(FormBuilder).nonNullable;
  private readonly copyService = inject(CopyService);
  private readonly notify = inject(NotificationService);
  private readonly injector = inject(Injector);

  readonly id = input.required<string>();

  readonly copy = signal<CopyDetail | null>(null);
  readonly activeFindingId = signal<number | null>(null);
  readonly editing = signal(false);
  /** 按「修改這裡」正在改的 finding；右欄會在它底下顯示例句按鈕 */
  readonly editingFindingId = signal<number | null>(null);
  /** 正在改的欄位：0 = 標題、1～n = 賣點、最後一個 = 描述 */
  private editField: number | null = null;
  readonly busy = signal(false);
  /** 第一次載入失敗（API 錯誤）：顯示錯誤畫面與「重新載入」 */
  readonly loadFailed = signal(false);
  /** 載入失敗的原因是 404（文案不存在）：錯誤畫面改說「找不到」，不提供重新載入 */
  readonly notFound = signal(false);

  readonly findings = computed(() => this.copy()?.check?.findings ?? []);
  /** 可以新增版本的狀態 */
  readonly editable = computed(() => ['DRAFT', 'CHECKED', 'REJECTED'].includes(this.copy()?.status ?? ''));
  /** 退回時顯示最新一筆審核紀錄的理由 */
  readonly rejectReason = computed(() => {
    const copy = this.copy();
    return copy?.status === 'REJECTED' ? (copy.reviewLogs[0]?.comment ?? null) : null;
  });

  readonly form = this.fb.group({
    title: ['', [Validators.required, Validators.maxLength(100)]],
    bullets: this.fb.array([0, 1, 2].map(() => this.fb.control('', [Validators.required, Validators.maxLength(100)]))),
    description: ['', Validators.required],
  });

  get bullets(): FormArray<FormControl<string>> {
    return this.form.controls.bullets;
  }

  ngOnInit(): void {
    this.load();
  }

  load(): void {
    this.loadFailed.set(false);
    this.copyService.get(Number(this.id())).subscribe({
      next: (copy) => this.copy.set(copy),
      error: (error: HttpErrorResponse) => {
        this.notFound.set(error.status === 404);
        this.loadFailed.set(true);
      },
    });
  }

  /** 點標色片段：右欄捲動到對應的說明 */
  selectFinding(findingId: number): void {
    this.activeFindingId.set(findingId);
    document.getElementById('finding-' + findingId)?.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }

  /**
   * 打開編輯表單。「編輯」按鈕會跟著消失，焦點要移到標題欄，不然會掉回頁面最上方。
   * 「修改這裡」會自己把焦點放到命中的欄位，所以傳 false。
   */
  startEdit(focusTitle = true): void {
    const version = this.copy()!.currentVersion;
    // 匯入的文案賣點數量不一定是 3 點，依版本內容重建賣點欄位，setValue 才不會因為數量不同而出錯
    this.bullets.clear();
    version.bullets.forEach(() =>
      this.bullets.push(this.fb.control('', [Validators.required, Validators.maxLength(100)])),
    );
    this.form.setValue({ title: version.title, bullets: version.bullets, description: version.description });
    this.editing.set(true);
    if (focusTitle) {
      this.focusLater(() => document.getElementById('edit-title')?.focus());
    }
  }

  /** 取消或儲存後關閉表單：表單消失，焦點回到「編輯」按鈕 */
  stopEdit(): void {
    this.editing.set(false);
    this.editingFindingId.set(null);
    this.editField = null;
    this.focusLater(() => document.getElementById('edit-start')?.focus());
  }

  /**
   * 修改這裡：打開編輯表單，游標跳到命中的欄位並選取命中的文字，使用者直接打字就能覆蓋。
   * 已經在編輯時不重設表單，保留還沒儲存的修改。
   */
  editAt(finding: Finding): void {
    const version = this.copy()!.currentVersion;
    if (!this.editing()) {
      this.startEdit(false);
    }
    const range = locateFinding(version, finding);
    this.activeFindingId.set(finding.id);
    this.editingFindingId.set(finding.id);
    this.editField = range ? range.field : 0;

    // 等 Angular 把表單畫出來，才找得到輸入框
    this.focusLater(() => {
      const element = this.fieldElement(this.editField!);
      if (!element) {
        return;
      }
      // 欄位還沒改過就用後端算好的位置；改過了就用文字重新找
      const original = [version.title, ...version.bullets, version.description][this.editField!];
      let start = range && element.value === original ? range.start : element.value.indexOf(finding.matchedText);
      let end = start + finding.matchedText.length;
      if (start < 0) {
        start = end = element.value.length; // 找不到（已經改掉了）：游標放在最後
      }
      element.focus();
      element.setSelectionRange(start, end);
    });
  }

  /** 點例句按鈕：用例句換掉目前選取的文字，再選取例句，想換另一個例句時可以直接再點 */
  useExample(example: string): void {
    if (this.editField === null) {
      return;
    }
    const element = this.fieldElement(this.editField);
    const control = this.fieldControl(this.editField);
    const value = control.value;
    const start = element?.selectionStart ?? value.length;
    const end = element?.selectionEnd ?? value.length;
    control.setValue(value.slice(0, start) + example + value.slice(end));
    setTimeout(() => {
      element?.focus();
      element?.setSelectionRange(start, start + example.length);
    });
  }

  saveVersion(): void {
    if (this.form.invalid) {
      this.form.markAllAsTouched();
      // 焦點移到第一個有錯的欄位，鍵盤與螢幕閱讀器使用者才知道要改哪裡
      this.focusLater(() =>
        document.querySelector<HTMLElement>('cc-copy-editor .edit-form .ng-invalid:is(input, textarea)')?.focus(),
      );
      return;
    }
    this.submitVersion(this.form.getRawValue(), '已儲存新版本並重新檢核');
  }

  recheck(): void {
    this.run(this.copyService.check(Number(this.id())), '檢核完成');
  }

  /** 採用建議：把該片段換成建議文字，存成新版本（後端會自動重新檢核） */
  adoptSuggestion(finding: Finding): void {
    const replacement = extractReplacement(finding.suggestion);
    const content = replacement ? applyReplacement(this.copy()!.currentVersion, finding, replacement) : null;
    if (!content) {
      this.editAt(finding); // 跨欄位無法自動替換，改成手動修改
      return;
    }
    this.submitVersion(content, `已把「${finding.matchedText}」改為「${replacement}」並重新檢核`);
  }

  /** 送審：只有 CHECKED 且沒有 HIGH 時按鈕才能按 */
  submit(): void {
    this.run(this.copyService.submit(Number(this.id())), '已送出審核');
  }

  /** 匯出：用 Blob 建立暫時的下載連結（因為要帶 token，不能直接用 <a href>） */
  exportFile(format: 'txt' | 'csv'): void {
    this.copyService.export(Number(this.id()), format).subscribe((blob) => {
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `copy-${this.id()}.${format}`;
      link.click();
      URL.revokeObjectURL(url);
    });
  }

  private submitVersion(content: CopyContent, message: string): void {
    this.run(this.copyService.addVersion(Number(this.id()), content), message, () => this.stopEdit());
  }

  /**
   * 等畫面更新完再執行（例如移焦點）。不用 setTimeout：app 開了 eventCoalescing，
   * setTimeout 執行時新元素可能還沒畫出來。
   */
  private focusLater(callback: () => void): void {
    afterNextRender(callback, { injector: this.injector });
  }

  /** 欄位編號對應的表單控制項 */
  private fieldControl(field: number): FormControl<string> {
    if (field === 0) {
      return this.form.controls.title;
    }
    if (field === this.bullets.length + 1) {
      return this.form.controls.description;
    }
    return this.bullets.at(field - 1);
  }

  /** 欄位編號對應的輸入框（id 寫在 html 樣板裡） */
  private fieldElement(field: number): HTMLInputElement | HTMLTextAreaElement | null {
    let id = 'edit-bullet-' + (field - 1);
    if (field === 0) {
      id = 'edit-title';
    } else if (field === this.bullets.length + 1) {
      id = 'edit-description';
    }
    return document.getElementById(id) as HTMLInputElement | HTMLTextAreaElement | null;
  }

  /** 執行會改變文案的動作：期間按鈕停用，成功後更新畫面；狀態衝突時重新載入 */
  private run(action: ReturnType<CopyService['get']>, message: string, onSuccess?: () => void): void {
    this.busy.set(true);
    action.subscribe({
      next: (copy) => {
        this.copy.set(copy);
        this.activeFindingId.set(null);
        this.busy.set(false);
        onSuccess?.();
        this.notify.info(message);
      },
      error: () => {
        this.busy.set(false);
        this.load(); // INVALID_STATE 或 LLM 失敗時，重新載入最新狀態
      },
    });
  }
}""", "typescript", path="src/app/features/copies/copy-editor/copy-editor.component.ts（修改）") +
     code("""<!-- 呼叫 API（檢核、儲存、送審…）期間：頂端進度條＋按鈕停用，防止重複送出 -->
<div class="busy-slot">
  @if (busy()) {
    <mat-progress-bar mode="indeterminate" aria-label="處理中" />
  }
</div>
<p class="cc-visually-hidden" role="status" aria-live="polite">{{ busy() ? '處理中，請稍候…' : '' }}</p>

@if (copy(); as c) {
  <header class="page-head">
    <div class="cc-page-header">
      <h1>{{ c.productName }}</h1>
      <a mat-stroked-button [routerLink]="['/copies', c.id, 'versions']">
        <mat-icon aria-hidden="true">history</mat-icon>
        版本紀錄
      </a>
    </div>
    <div class="meta">
      <cc-status-badge [status]="c.status" />
      <span>第 {{ c.currentVersion.versionNo }} 版</span>
      <span aria-hidden="true">·</span>
      <span>{{ c.source === 'GENERATED' ? 'AI 生成' : '匯入' }}</span>
    </div>
  </header>

  @if (rejectReason(); as reason) {
    <div class="banner reject" role="alert">
      <mat-icon aria-hidden="true">undo</mat-icon>
      <div>
        <strong>主管退回：</strong>{{ reason }}
        <p>請修改後儲存新版本，再重新送審。</p>
      </div>
    </div>
  }

  <!-- 原文與檢核結果並排：容器夠寬時左右兩欄，窄時上下排列（用容器寬度判斷，不受側邊選單影響） -->
  <div class="layout">
    <div class="columns">
      <section class="panel" aria-labelledby="original-title">
        <div class="panel-head">
          <h2 id="original-title">原文</h2>
          @if (c.check; as check) {
            <div class="summary" role="group" aria-label="檢核摘要">
              @if (check.summary.high + check.summary.medium + check.summary.hint === 0) {
                <cc-risk-badge level="PASS" />
              } @else {
                <cc-risk-badge level="HIGH" [count]="check.summary.high" />
                <cc-risk-badge level="MEDIUM" [count]="check.summary.medium" />
                <cc-risk-badge level="HINT" [count]="check.summary.hint" />
              }
            </div>
          }
        </div>

        @if (editing()) {
          <form class="edit-form" [formGroup]="form" (ngSubmit)="saveVersion()">
            <mat-form-field appearance="outline">
              <mat-label>標題</mat-label>
              <input matInput id="edit-title" formControlName="title" />
              <mat-hint align="end">{{ form.controls.title.value.length }} / 100</mat-hint>
              @if (form.controls.title.hasError('required')) {
                <mat-error>請輸入標題</mat-error>
              } @else if (form.controls.title.hasError('maxlength')) {
                <mat-error>標題最多 100 字</mat-error>
              }
            </mat-form-field>
            @for (bullet of bullets.controls; track $index; let i = $index) {
              <mat-form-field appearance="outline">
                <mat-label>賣點 {{ i + 1 }}</mat-label>
                <input matInput [id]="'edit-bullet-' + i" [formControl]="bullet" />
                <mat-hint align="end">{{ bullet.value.length }} / 100</mat-hint>
                @if (bullet.hasError('required')) {
                  <mat-error>賣點不可空白</mat-error>
                } @else if (bullet.hasError('maxlength')) {
                  <mat-error>每點最多 100 字</mat-error>
                }
              </mat-form-field>
            }
            <mat-form-field appearance="outline">
              <mat-label>描述</mat-label>
              <textarea matInput id="edit-description" formControlName="description" rows="8"></textarea>
              @if (form.controls.description.hasError('required')) {
                <mat-error>請輸入描述</mat-error>
              }
            </mat-form-field>
            <div class="cc-actions">
              <button mat-flat-button type="submit" [disabled]="busy()">
                <mat-icon aria-hidden="true">save</mat-icon>
                {{ busy() ? '儲存並檢核中…' : '儲存新版本' }}
              </button>
              <button mat-button type="button" (click)="stopEdit()" [disabled]="busy()">取消</button>
            </div>
          </form>
        } @else {
          <div class="text-box">
            <cc-highlighted-text
              [text]="c.currentVersion.fullText"
              [findings]="findings()"
              [activeFindingId]="activeFindingId()"
              (findingClick)="selectFinding($event)" />
          </div>
          @if (findings().length > 0) {
            <p class="tip legend">
              <mat-icon aria-hidden="true">touch_app</mat-icon>
              <span>標色字句可以點選或用 Tab 鍵移動，會顯示違反的法規與原因，並在檢核結果中定位說明。</span>
            </p>
          }
          @if (editable()) {
            <button mat-stroked-button type="button" id="edit-start" (click)="startEdit()" [disabled]="busy()">
              <mat-icon aria-hidden="true">edit</mat-icon>
              編輯
            </button>
          }
        }
      </section>

      <section class="panel results" aria-labelledby="results-title">
        <div class="panel-head">
          <h2 id="results-title">檢核結果與建議</h2>
        </div>
        @if (c.check) {
          <cc-finding-list
            [findings]="findings()"
            [activeFindingId]="activeFindingId()"
            [readonly]="!editable()"
            [busy]="busy()"
            [editing]="editing()"
            [editingFindingId]="editingFindingId()"
            (selectFinding)="selectFinding($event)"
            (adopt)="adoptSuggestion($event)"
            (editAt)="editAt($event)"
            (useExample)="useExample($event)" />
        } @else {
          <!-- 空狀態：這個版本還沒有檢核紀錄 -->
          <div class="cc-state">
            <mat-icon class="cc-state-icon" aria-hidden="true">pending_actions</mat-icon>
            <p class="cc-state-title">這個版本還沒完成檢核</p>
            <p class="tip">按下方「重新檢核」，系統會比對法規規則並由 AI 判斷，通常 15 秒內完成。</p>
          </div>
        }
      </section>
    </div>
  </div>

  <div class="action-bar">
    @if (c.status === 'DRAFT') {
      <button mat-flat-button type="button" (click)="recheck()" [disabled]="busy()">
        <mat-icon aria-hidden="true">fact_check</mat-icon>
        {{ busy() ? '檢核中…' : '重新檢核' }}
      </button>
    }
    @if (c.status === 'CHECKED') {
      <button
        mat-flat-button
        type="button"
        (click)="submit()"
        [disabled]="busy() || !c.check?.submittable"
        [attr.aria-describedby]="c.check?.submittable ? null : 'submit-blocked'">
        <mat-icon aria-hidden="true">send</mat-icon>
        送審
      </button>
      @if (!c.check?.submittable) {
        <!-- 不用 tooltip：停用的按鈕拿不到 focus，鍵盤使用者看不到原因，所以直接顯示文字 -->
        <p class="blocked" id="submit-blocked">
          <mat-icon aria-hidden="true">error</mat-icon>
          <span>仍有高風險詞句，需修改後才能送審。</span>
        </p>
      }
    }
    @if (c.status === 'SUBMITTED') {
      <p class="waiting">
        <mat-icon aria-hidden="true">hourglass_top</mat-icon>
        <span>審核中，請等待主管核准。</span>
      </p>
    }
    @if (c.status === 'APPROVED') {
      <button mat-flat-button type="button" [matMenuTriggerFor]="exportMenu">
        <mat-icon aria-hidden="true">download</mat-icon>
        匯出
      </button>
      <mat-menu #exportMenu="matMenu">
        <button mat-menu-item type="button" (click)="exportFile('txt')">純文字（.txt）</button>
        <button mat-menu-item type="button" (click)="exportFile('csv')">試算表（.csv）</button>
      </mat-menu>
    }
  </div>

  <cc-disclaimer />
} @else if (loadFailed()) {
  <!-- 錯誤狀態：文案不存在（404）或其他 API 失敗 -->
  <div class="cc-state cc-state--error" role="alert">
    @if (notFound()) {
      <mat-icon class="cc-state-icon" aria-hidden="true">search_off</mat-icon>
      <h1 class="cc-state-title">找不到這份文案</h1>
      <p class="tip">這份文案可能已被刪除，或網址有誤。</p>
      <div class="cc-actions">
        <a mat-flat-button routerLink="/copies">回我的文案</a>
      </div>
    } @else {
      <mat-icon class="cc-state-icon" aria-hidden="true">cloud_off</mat-icon>
      <h1 class="cc-state-title">無法載入這份文案</h1>
      <p class="tip">可能是網路不穩或伺服器暫時沒有回應，請稍後再試。</p>
      <div class="cc-actions">
        <button mat-flat-button type="button" (click)="load()">
          <mat-icon aria-hidden="true">refresh</mat-icon>
          重新載入
        </button>
        <a mat-button routerLink="/copies">回我的文案</a>
      </div>
    }
  </div>
} @else {
  <!-- 載入中：骨架畫面，保留版面位置 -->
  <div class="skeleton" role="status" aria-label="文案載入中">
    <div class="cc-bone bone-title"></div>
    <div class="cc-bone bone-line"></div>
    <div class="skeleton-columns">
      <div class="cc-bone bone-block"></div>
      <div class="cc-bone bone-block"></div>
    </div>
  </div>
}""", "xml", path="src/app/features/copies/copy-editor/copy-editor.component.html（修改）") +
     points(
        "送審按鈕只在 CHECKED 顯示；<code>submittable</code> 為 false 時 disabled，並在按鈕旁直接顯示「仍有高風險詞句，需修改後才能送審」。",
        "為什麼不用 tooltip？停用的按鈕拿不到焦點，用鍵盤的人永遠看不到 tooltip。直接顯示文字，再用 <code>aria-describedby</code> 把說明和按鈕連起來，螢幕閱讀器念到按鈕時也會念出原因。",
        "下載：用 Blob 建立暫時網址，模擬點擊 <code>&lt;a download&gt;</code>，再釋放網址。") +
     code("""/* 送審被擋下的原因、等待審核的說明：圖示＋文字 */
.blocked,
.waiting {
  display: flex;
  gap: var(--cc-space-sm);
  align-items: center;
}

.blocked {
  color: var(--mat-sys-error);
}

.waiting {
  color: var(--cc-warning);
}""", "scss", path="src/app/features/copies/copy-editor/copy-editor.component.scss（在「下方操作列」後面加入）")),

    ("list", "待審清單", WP.f(f"{A}/features/review/review-list/review-list.component.ts", "typescript") +
     WP.f(f"{A}/features/review/review-list/review-list.component.html", "xml") +
     WP.f(f"{A}/features/review/review-list/review-list.component.scss", "scss") +
     points(
        "載入中、錯誤、空狀態和「我的文案」一致；沒有待審文案時顯示「目前沒有待審核的文案」的空狀態，而不是一張空表格。")),

    ("page", "審核頁", code("""import { HttpErrorResponse } from '@angular/common/http';
import { Component, OnInit, computed, inject, input, signal } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatDialog } from '@angular/material/dialog';
import { MatIconModule } from '@angular/material/icon';
import { MatProgressBarModule } from '@angular/material/progress-bar';
import { Router, RouterLink } from '@angular/router';

import { CopyService } from '../../../core/api/copy.service';
import { CopyDetail, ReviewRequest } from '../../../core/api/models';
import { NotificationService } from '../../../core/notify/notification.service';
import { ConfirmDialogComponent, ConfirmDialogData } from '../../../shared/confirm-dialog/confirm-dialog.component';
import { DisclaimerComponent } from '../../../shared/disclaimer/disclaimer.component';
import { HighlightedTextComponent } from '../../../shared/highlighted-text/highlighted-text.component';
import { RiskBadgeComponent } from '../../../shared/risk-badge/risk-badge.component';
import { StatusBadgeComponent } from '../../../shared/status-badge/status-badge.component';
import { FindingListComponent } from '../../copies/finding-list/finding-list.component';

/** 審核頁（/review/:id）：唯讀的標色檢視與檢核結果，加上核准、退回 */
@Component({
  selector: 'cc-review-page',
  imports: [
    RouterLink,
    MatButtonModule,
    MatIconModule,
    MatProgressBarModule,
    HighlightedTextComponent,
    FindingListComponent,
    StatusBadgeComponent,
    RiskBadgeComponent,
    DisclaimerComponent,
  ],
  templateUrl: './review-page.component.html',
  styleUrl: './review-page.component.scss',
})
export class ReviewPageComponent implements OnInit {
  private readonly copyService = inject(CopyService);
  private readonly dialog = inject(MatDialog);
  private readonly router = inject(Router);
  private readonly notify = inject(NotificationService);

  readonly id = input.required<string>();
  readonly copy = signal<CopyDetail | null>(null);
  readonly activeFindingId = signal<number | null>(null);
  readonly busy = signal(false);
  /** API 錯誤：顯示錯誤畫面與「重新載入」 */
  readonly loadFailed = signal(false);
  /** 載入失敗的原因是 404（文案不存在）：錯誤畫面改說「找不到」，不提供重新載入 */
  readonly notFound = signal(false);
  readonly findings = computed(() => this.copy()?.check?.findings ?? []);

  ngOnInit(): void {
    this.load();
  }

  load(): void {
    this.loadFailed.set(false);
    this.copyService.get(Number(this.id())).subscribe({
      next: (copy) => this.copy.set(copy),
      error: (error: HttpErrorResponse) => {
        this.notFound.set(error.status === 404);
        this.loadFailed.set(true);
      },
    });
  }

  selectFinding(findingId: number): void {
    this.activeFindingId.set(findingId);
    document.getElementById('finding-' + findingId)?.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }

  approve(): void {
    this.openDialog({ title: '核准文案', message: '確定核准這份文案嗎？核准後採購人員就能匯出定稿。', confirmText: '核准' })
      .afterClosed()
      .subscribe((result) => {
        if (result) {
          this.send({ action: 'APPROVE', comment: null }, '已核准');
        }
      });
  }

  /** 退回必填理由（前端 SPEC 4.6） */
  reject(): void {
    this.openDialog({
      title: '退回文案',
      message: '請說明需要修改的地方，採購人員會在文案頁看到。',
      confirmText: '退回',
      requireReason: true,
      reasonLabel: '退回理由',
    })
      .afterClosed()
      .subscribe((reason?: string) => {
        if (reason) {
          this.send({ action: 'REJECT', comment: reason }, '已退回');
        }
      });
  }

  private openDialog(data: ConfirmDialogData) {
    return this.dialog.open(ConfirmDialogComponent, { data, width: '480px' });
  }

  private send(request: ReviewRequest, message: string): void {
    this.busy.set(true);
    this.copyService.review(Number(this.id()), request).subscribe({
      next: () => {
        this.notify.info(message);
        this.router.navigate(['/review']);
      },
      error: () => this.busy.set(false),
    });
  }
}""", "typescript", path="src/app/features/review/review-page/review-page.component.ts") +
     code("""<!-- 送出核准／退回期間：頂端進度條＋按鈕停用，防止重複送出 -->
<div class="busy-slot">
  @if (busy()) {
    <mat-progress-bar mode="indeterminate" aria-label="處理中" />
  }
</div>
<p class="cc-visually-hidden" role="status" aria-live="polite">{{ busy() ? '處理中，請稍候…' : '' }}</p>

@if (copy(); as c) {
  <header class="page-head">
    <div class="cc-page-header">
      <h1>審核：{{ c.productName }}</h1>
      <div class="cc-actions">
        <a mat-stroked-button [routerLink]="['/copies', c.id, 'versions']">
          <mat-icon aria-hidden="true">history</mat-icon>
          版本紀錄
        </a>
        <a mat-button routerLink="/review">
          <mat-icon aria-hidden="true">arrow_back</mat-icon>
          回待審清單
        </a>
      </div>
    </div>
    <div class="meta">
      <cc-status-badge [status]="c.status" />
      <span>第 {{ c.currentVersion.versionNo }} 版</span>
      <!-- 分隔點和來源包在一起，換行時不會只剩一個點掛在行尾 -->
      <span class="nowrap"><span aria-hidden="true">·&nbsp;</span>{{ c.source === 'GENERATED' ? 'AI 生成' : '匯入' }}</span>
    </div>
  </header>

  <!-- 原文與檢核結果並排：容器夠寬時左右兩欄，窄時上下排列 -->
  <div class="layout">
    <div class="columns">
      <section class="panel" aria-labelledby="original-title">
        <div class="panel-head">
          <h2 id="original-title">原文</h2>
          @if (c.check; as check) {
            <div class="summary" role="group" aria-label="檢核摘要">
              @if (check.summary.high + check.summary.medium + check.summary.hint === 0) {
                <cc-risk-badge level="PASS" />
              } @else {
                <cc-risk-badge level="HIGH" [count]="check.summary.high" />
                <cc-risk-badge level="MEDIUM" [count]="check.summary.medium" />
                <cc-risk-badge level="HINT" [count]="check.summary.hint" />
              }
            </div>
          }
        </div>
        <div class="text-box">
          <cc-highlighted-text
            [text]="c.currentVersion.fullText"
            [findings]="findings()"
            [activeFindingId]="activeFindingId()"
            (findingClick)="selectFinding($event)" />
        </div>
        @if (findings().length > 0) {
          <p class="cc-tip legend">
            <mat-icon aria-hidden="true">touch_app</mat-icon>
            <span>標色字句可以點選或用 Tab 鍵移動，會在檢核結果中定位說明。</span>
          </p>
        }
      </section>

      <section class="panel results" aria-labelledby="results-title">
        <div class="panel-head">
          <h2 id="results-title">檢核結果</h2>
        </div>
        @if (c.check) {
          <cc-finding-list
            [findings]="findings()"
            [activeFindingId]="activeFindingId()"
            [readonly]="true"
            (selectFinding)="selectFinding($event)" />
        } @else {
          <div class="cc-state">
            <mat-icon class="cc-state-icon" aria-hidden="true">pending_actions</mat-icon>
            <p class="cc-state-title">這個版本沒有檢核紀錄</p>
            <p class="cc-tip">請直接閱讀原文判斷，或退回請採購人員重新檢核。</p>
          </div>
        }
      </section>
    </div>
  </div>

  <div class="action-bar">
    @if (c.status === 'SUBMITTED') {
      <button mat-flat-button type="button" (click)="approve()" [disabled]="busy()">
        <mat-icon aria-hidden="true">check</mat-icon>
        核准
      </button>
      <button mat-stroked-button type="button" (click)="reject()" [disabled]="busy()">
        <mat-icon aria-hidden="true">undo</mat-icon>
        退回
      </button>
      <p class="cc-tip">核准後採購人員就能匯出定稿；退回需要填寫理由。</p>
    } @else {
      <p class="not-reviewable">
        <mat-icon aria-hidden="true">info</mat-icon>
        <span>這份文案目前不是「審核中」，不能審核。</span>
      </p>
    }
  </div>

  <cc-disclaimer />
} @else if (loadFailed()) {
  <!-- 錯誤狀態：文案不存在（404）或其他 API 失敗 -->
  <div class="cc-state cc-state--error" role="alert">
    @if (notFound()) {
      <mat-icon class="cc-state-icon" aria-hidden="true">search_off</mat-icon>
      <h1 class="cc-state-title">找不到這份文案</h1>
      <p class="cc-tip">這份文案可能已被刪除，或網址有誤。</p>
      <div class="cc-actions">
        <a mat-flat-button routerLink="/review">回待審清單</a>
      </div>
    } @else {
      <mat-icon class="cc-state-icon" aria-hidden="true">cloud_off</mat-icon>
      <h1 class="cc-state-title">無法載入這份文案</h1>
      <p class="cc-tip">可能是網路不穩或伺服器暫時沒有回應，請稍後再試。</p>
      <div class="cc-actions">
        <button mat-flat-button type="button" (click)="load()">
          <mat-icon aria-hidden="true">refresh</mat-icon>
          重新載入
        </button>
        <a mat-button routerLink="/review">回待審清單</a>
      </div>
    }
  </div>
} @else {
  <!-- 載入中：骨架畫面，保留版面位置 -->
  <div class="skeleton" role="status" aria-label="文案載入中">
    <div class="cc-bone bone-title"></div>
    <div class="cc-bone bone-line"></div>
    <div class="skeleton-columns">
      <div class="cc-bone bone-block"></div>
      <div class="cc-bone bone-block"></div>
    </div>
  </div>
}""", "xml", path="src/app/features/review/review-page/review-page.component.html") +
     WP.f(f"{A}/features/review/review-page/review-page.component.scss", "scss") +
     points(
        "重用第 10 章的標色元件與第 13 章的檢核結果清單（readonly）；版面（兩欄卡片、骨架、錯誤畫面）和文案編輯器一致，主管不用重新學。",
        "不是「審核中」的文案，操作列改成說明文字，不顯示核准／退回按鈕。",
        "退回用第 10 章的確認對話框，<code>requireReason: true</code>；按取消時對話框回傳 undefined，不送出。")),

    ("routes", "路由", code("""import { Routes } from '@angular/router';

import { authGuard, homeRedirectGuard, roleGuard } from './core/auth/auth.guards';
import { LayoutComponent } from './core/layout/layout.component';

/**
 * 路由（前端 SPEC 第 3 節）。
 * 登入頁在外框之外；其他頁面都在 LayoutComponent 底下，先經過 authGuard 確認已登入，
 * 再用 roleGuard 檢查角色。
 */
export const routes: Routes = [
  {
    path: 'login',
    loadComponent: () => import('./features/auth/login/login.component').then((m) => m.LoginComponent),
    title: '登入',
  },
  {
    path: '',
    component: LayoutComponent,
    canActivate: [authGuard],
    children: [
      {
        // 首頁依角色導向：BUYER、ADMIN → 我的文案；REVIEWER → 待審核
        path: '',
        pathMatch: 'full',
        canActivate: [homeRedirectGuard],
        children: [],
      },
      {
        path: 'products',
        canActivate: [roleGuard(['BUYER', 'ADMIN'])],
        loadComponent: () =>
          import('./features/products/product-list/product-list.component').then((m) => m.ProductListComponent),
        title: '商品',
      },
      {
        path: 'products/new',
        canActivate: [roleGuard(['BUYER', 'ADMIN'])],
        loadComponent: () =>
          import('./features/products/product-form/product-form.component').then((m) => m.ProductFormComponent),
        title: '新增商品',
      },
      {
        path: 'products/:id/edit',
        canActivate: [roleGuard(['BUYER', 'ADMIN'])],
        loadComponent: () =>
          import('./features/products/product-form/product-form.component').then((m) => m.ProductFormComponent),
        title: '編輯商品',
      },
      {
        path: 'copies',
        canActivate: [roleGuard(['BUYER', 'ADMIN'])],
        loadComponent: () => import('./features/copies/copy-list/copy-list.component').then((m) => m.CopyListComponent),
        title: '我的文案',
      },
      {
        path: 'copies/new',
        canActivate: [roleGuard(['BUYER', 'ADMIN'])],
        loadComponent: () => import('./features/copies/copy-new/copy-new.component').then((m) => m.CopyNewComponent),
        title: '新增文案',
      },
      {
        path: 'copies/:id',
        canActivate: [roleGuard(['BUYER', 'ADMIN'])],
        loadComponent: () =>
          import('./features/copies/copy-editor/copy-editor.component').then((m) => m.CopyEditorComponent),
        title: '文案編輯器',
      },
      {
        // 版本紀錄所有角色都能看（主管審核時也會參考）
        path: 'copies/:id/versions',
        loadComponent: () =>
          import('./features/copies/copy-versions/copy-versions.component').then((m) => m.CopyVersionsComponent),
        title: '版本紀錄',
      },
      {
        path: 'review',
        canActivate: [roleGuard(['REVIEWER', 'ADMIN'])],
        loadComponent: () =>
          import('./features/review/review-list/review-list.component').then((m) => m.ReviewListComponent),
        title: '待審核',
      },
      {
        path: 'review/:id',
        canActivate: [roleGuard(['REVIEWER', 'ADMIN'])],
        loadComponent: () =>
          import('./features/review/review-page/review-page.component').then((m) => m.ReviewPageComponent),
        title: '審核',
      },
      {
        path: 'admin/categories',
        canActivate: [roleGuard(['ADMIN'])],
        loadComponent: () =>
          import('./features/admin/category-list/category-list.component').then((m) => m.CategoryListComponent),
        title: '品類維護',
      },
      {
        path: 'forbidden',
        loadComponent: () => import('./features/forbidden/forbidden.component').then((m) => m.ForbiddenComponent),
        title: '無權限',
      },
      {
        // 其他網址：顯示「找不到頁面」（放最後，前面的路由都沒對到才會到這裡）
        path: '**',
        loadComponent: () => import('./features/not-found/not-found.component').then((m) => m.NotFoundComponent),
        title: '找不到頁面',
      },
    ],
  },
];""", "typescript", path="src/app/app.routes.ts（修改）")),

    ("test", "測試", code(r"""import { HttpErrorResponse } from '@angular/common/http';
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { MatDialog } from '@angular/material/dialog';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { provideRouter } from '@angular/router';
import { of, throwError } from 'rxjs';

import { CopyService } from '../../../core/api/copy.service';
import { CopyDetail } from '../../../core/api/models';
import { NotificationService } from '../../../core/notify/notification.service';
import { ReviewPageComponent } from './review-page.component';

const submitted = {
  id: 7,
  productId: 1,
  productName: '冷泡烏龍茶包',
  source: 'IMPORTED',
  status: 'SUBMITTED',
  currentVersion: { versionNo: 2, title: 't', bullets: ['a', 'b', 'c'], description: 'd', fullText: 't\na\nb\nc\nd', createdAt: '' },
  check: { summary: { high: 0, medium: 0, hint: 0 }, submittable: false, findings: [] },
  reviewLogs: [],
} as CopyDetail;

describe('ReviewPageComponent', () => {
  let fixture: ComponentFixture<ReviewPageComponent>;
  let copySpy: jasmine.SpyObj<CopyService>;
  let dialogSpy: jasmine.SpyObj<MatDialog>;

  function dialogReturns(value: unknown): void {
    dialogSpy.open.and.returnValue({ afterClosed: () => of(value) } as ReturnType<MatDialog['open']>);
  }

  beforeEach(async () => {
    copySpy = jasmine.createSpyObj<CopyService>('CopyService', ['get', 'review']);
    copySpy.get.and.returnValue(of(submitted));
    copySpy.review.and.returnValue(of(submitted));
    dialogSpy = jasmine.createSpyObj<MatDialog>('MatDialog', ['open']);
    await TestBed.configureTestingModule({
      imports: [ReviewPageComponent],
      providers: [
        provideRouter([]),
        provideNoopAnimations(),
        { provide: CopyService, useValue: copySpy },
        { provide: MatDialog, useValue: dialogSpy },
        { provide: NotificationService, useValue: jasmine.createSpyObj('NotificationService', ['info', 'error']) },
      ],
    }).compileComponents();
    fixture = TestBed.createComponent(ReviewPageComponent);
    fixture.componentRef.setInput('id', '7');
    fixture.detectChanges();
  });

  it('退回時把對話框輸入的理由送給後端', () => {
    dialogReturns('第二點賣點語氣太誇張');
    fixture.componentInstance.reject();
    expect(copySpy.review).toHaveBeenCalledWith(7, { action: 'REJECT', comment: '第二點賣點語氣太誇張' });
  });

  it('退回對話框按取消時不送出', () => {
    dialogReturns(undefined);
    fixture.componentInstance.reject();
    expect(copySpy.review).not.toHaveBeenCalled();
  });

  it('核准', () => {
    dialogReturns(true);
    fixture.componentInstance.approve();
    expect(copySpy.review).toHaveBeenCalledWith(7, { action: 'APPROVE', comment: null });
  });

  it('載入失敗時顯示錯誤畫面，按重新載入後再呼叫一次 API', () => {
    // 模擬第一次載入就失敗：畫面上還沒有文案
    fixture.componentInstance.copy.set(null);
    copySpy.get.and.returnValue(throwError(() => new Error('network')));
    fixture.componentInstance.load();
    fixture.detectChanges();
    expect(fixture.nativeElement.querySelector('[role="alert"]')?.textContent).toContain('無法載入這份文案');

    copySpy.get.and.returnValue(of(submitted));
    fixture.componentInstance.load();
    fixture.detectChanges();
    expect(fixture.nativeElement.querySelector('[role="alert"]')).toBeNull();
    expect(copySpy.get).toHaveBeenCalledTimes(3);
  });

  it('文案不存在（404）時顯示「找不到這份文案」，不提供重新載入', () => {
    fixture.componentInstance.copy.set(null);
    copySpy.get.and.returnValue(throwError(() => new HttpErrorResponse({ status: 404 })));
    fixture.componentInstance.load();
    fixture.detectChanges();
    const alert: HTMLElement = fixture.nativeElement.querySelector('[role="alert"]');
    expect(alert.textContent).toContain('找不到這份文案');
    expect(alert.textContent).not.toContain('重新載入');
  });
});""", "typescript", path="src/app/features/review/review-page/review-page.component.spec.ts") +
     code(r"""import { ComponentFixture, TestBed, fakeAsync, tick } from '@angular/core/testing';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { provideRouter } from '@angular/router';
import { of } from 'rxjs';

import { CopyService } from '../../../core/api/copy.service';
import { CopyDetail } from '../../../core/api/models';
import { NotificationService } from '../../../core/notify/notification.service';
import { CopyEditorComponent } from './copy-editor.component';

const detail: CopyDetail = {
  id: 7,
  productId: 1,
  productName: '冷泡烏龍茶包',
  source: 'IMPORTED',
  status: 'CHECKED',
  currentVersion: {
    versionNo: 1,
    title: '冷泡烏龍',
    bullets: ['清香', '回甘', '方便'],
    description: '增強免疫力的好茶',
    fullText: '冷泡烏龍\n清香\n回甘\n方便\n增強免疫力的好茶',
    createdAt: '',
  },
  check: {
    summary: { high: 0, medium: 1, hint: 0 },
    submittable: true,
    findings: [
      {
        id: 31,
        matchedText: '增強免疫力',
        start: 14,
        end: 19,
        riskLevel: 'MEDIUM',
        detector: 'RULE',
        legalBasis: '準則第 4 條',
        reason: '易生誤解',
        suggestion: '改為「營養補給」',
      },
    ],
  },
  reviewLogs: [],
};

describe('CopyEditorComponent', () => {
  let fixture: ComponentFixture<CopyEditorComponent>;
  let copySpy: jasmine.SpyObj<CopyService>;

  beforeEach(async () => {
    copySpy = jasmine.createSpyObj<CopyService>('CopyService', ['get', 'addVersion', 'check', 'submit', 'export']);
    copySpy.get.and.returnValue(of(detail));
    await TestBed.configureTestingModule({
      imports: [CopyEditorComponent],
      providers: [
        provideRouter([]),
        provideNoopAnimations(),
        { provide: CopyService, useValue: copySpy },
        { provide: NotificationService, useValue: jasmine.createSpyObj('NotificationService', ['info', 'error']) },
      ],
    }).compileComponents();
    fixture = TestBed.createComponent(CopyEditorComponent);
    fixture.componentRef.setInput('id', '7');
    fixture.detectChanges();
  });

  it('用後端的 fullText 與 findings 標色', () => {
    const risk: HTMLElement = fixture.nativeElement.querySelector('cc-highlighted-text .risk');
    expect(risk.textContent).toBe('增強免疫力');
  });

  it('採用建議：替換片段後呼叫新增版本', () => {
    copySpy.addVersion.and.returnValue(of(detail));
    fixture.componentInstance.adoptSuggestion(detail.check!.findings[0]);

    expect(copySpy.addVersion).toHaveBeenCalledWith(7, {
      title: '冷泡烏龍',
      bullets: ['清香', '回甘', '方便'],
      description: '營養補給的好茶',
    });
  });

  it('修改這裡：打開編輯表單並選取命中的文字', fakeAsync(() => {
    fixture.componentInstance.editAt(detail.check!.findings[0]);
    fixture.detectChanges();
    tick();

    const textarea: HTMLTextAreaElement = fixture.nativeElement.querySelector('#edit-description');
    expect(document.activeElement).toBe(textarea);
    expect(textarea.value.slice(textarea.selectionStart, textarea.selectionEnd)).toBe('增強免疫力');
  }));

  it('套用例句：換掉選取的文字，還沒存成新版本', fakeAsync(() => {
    fixture.componentInstance.editAt(detail.check!.findings[0]);
    fixture.detectChanges();
    tick();

    fixture.componentInstance.useExample('營養補給');
    tick();
    expect(fixture.componentInstance.form.controls.description.value).toBe('營養補給的好茶');
    expect(copySpy.addVersion).not.toHaveBeenCalled();
  }));

  it('賣點不是 3 點時也能進入編輯', () => {
    fixture.componentInstance.copy.set({
      ...detail,
      currentVersion: { ...detail.currentVersion, bullets: ['清香', '回甘', '方便', '好喝'] },
    });
    fixture.componentInstance.startEdit();
    expect(fixture.componentInstance.bullets.length).toBe(4);
  });

  it('退回時在頁面頂端顯示最新一筆退回理由', () => {
    fixture.componentInstance.copy.set({
      ...detail,
      status: 'REJECTED',
      reviewLogs: [{ id: 1, reviewerName: '主管', action: 'REJECT', comment: '語氣太誇張', createdAt: '' }],
    });
    fixture.detectChanges();
    expect(fixture.nativeElement.querySelector('.banner.reject').textContent).toContain('語氣太誇張');
  });

  it('有高風險時送審按鈕 disabled', () => {
    fixture.componentInstance.copy.set({
      ...detail,
      check: { ...detail.check!, summary: { high: 1, medium: 0, hint: 0 }, submittable: false },
    });
    fixture.detectChanges();
    const button = Array.from<HTMLButtonElement>(fixture.nativeElement.querySelectorAll('.action-bar button')).find(
      (b) => b.textContent?.includes('送審'),
    );
    expect(button?.disabled).toBeTrue();
  });

  it('可以送審時呼叫 submit', () => {
    copySpy.submit.and.returnValue(of({ ...detail, status: 'SUBMITTED' }));
    fixture.componentInstance.submit();
    expect(copySpy.submit).toHaveBeenCalledWith(7);
    expect(fixture.componentInstance.copy()?.status).toBe('SUBMITTED');
  });
});""", "typescript", path="src/app/features/copies/copy-editor/copy-editor.component.spec.ts（修改）") +
     points(
        "<code>MatDialog</code> 用假的 spy 取代，<code>afterClosed()</code> 回傳想測的結果。") +
     term("npm test -- --watch=false") +
     check("<p>全部通過。</p>")),

    ("run", "走一次完整流程", check("""<ol class="plain">
<li>buyer：文案沒有 HIGH 時按「送審」。</li>
<li>reviewer 登入 → 待審核 → 點文案 → 退回，不填理由會顯示「必須填寫理由」。</li>
<li>buyer：文案頁頂端看到退回理由 → 編輯 → 儲存新版本 → 再送審。</li>
<li>reviewer 核准 → buyer 按「匯出」下載 csv。</li>
</ol>""")),

    ("commit", "提交到 Git", term("""git checkout -b feature/review-pages
git add .
git commit -m "feat: 送審、匯出、待審清單與審核頁"
git push -u origin feature/review-pages""")),

]


# ───────────────────────── 第 18 章 後台頁面 ─────────────────────────
W18 = Snap(WEB, "feat: 後台頁面（品類、法規規則與 CSV 匯入、文案模板）")
CH18_GOAL = ("""<p class="lead">管理員的三個後台頁：品類（新增、編輯）、法規規則（篩選、搜尋、CSV 匯入）、文案模板（佔位符提示、範例文案）。</p>
""" +
     shot("admin-rules.png", "法規規則：CSV 匯入後顯示成功與失敗筆數") +
     """
<div class="meta"><span><b>預計時間</b> 2～3 小時</span><span><b>先完成</b> 後端第 17 章</span><span><b>對應 SPEC</b> 前端 4.7</span></div>""")

CH18 = [
    ("api", "型別與 service", W18.add(f"{A}/core/api/models.ts", "typescript", "在最後加入") +
     W18.f(f"{A}/core/api/category.service.ts", "typescript", "修改") +
     W18.f(f"{A}/core/api/rule.service.ts", "typescript") +
     W18.add(f"{A}/core/api/template.service.ts", "typescript") +
     points(
        "<code>Omit&lt;Rule, 'id' | 'categoryCode'&gt;</code>：從既有型別去掉幾個欄位，不用重寫一次。",
        "上傳檔案用 <code>FormData</code>，HttpClient 會自動用 multipart/form-data 送出。")),

    ("categories", "品類維護", "<p>三個後台頁面（品類、規則、模板）的篩選列、啟用標籤與表單對話框長得一樣，共用的樣式先加進 <code>styles.scss</code>：</p>" +
     code("""
/* ---------- 後台列表共用（品類、規則、模板） ---------- */

/* 篩選列：欄位並排，窄時換行 */
.cc-filters {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--cc-space-sm) var(--cc-space-md);
  margin-bottom: var(--cc-space-md);

  mat-form-field {
    flex: 0 1 240px;
    min-width: 180px;
  }
}

/* 「共 N 筆」：篩選後的結果數，螢幕閱讀器會念出變化 */
.cc-result-count {
  margin: 0 0 0 auto;
  color: var(--mat-sys-on-surface-variant);
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
}

/* 停用的列：文字變淡，但對比仍 ≥ 4.5:1（用 on-surface-variant，不用 opacity） */
.cc-row-disabled td {
  color: var(--mat-sys-on-surface-variant);
}

/* ---------- 後台表單對話框共用（品類、規則、模板） ---------- */

/*
 * 對話框寬度在 dialog.open() 設定（width 固定寬＋maxWidth: '95vw'），表單只填滿內容區。
 * 不在這裡用 vw 算寬度：內容區出現垂直捲軸時會再少 15px，手機上會多出水平捲軸。
 */
.cc-dialog-form {
  display: grid;
  gap: var(--cc-space-xs);
  padding-top: var(--cc-space-xs); // 第一個欄位的浮動標籤不要被標題下緣切到

  mat-form-field {
    width: 100%;
  }

  p {
    margin: 0;
  }

  /* 表單／群組最上方的說明：和下面欄位的浮動標籤拉開距離 */
  > .cc-tip:first-child,
  .cc-dialog-group > legend + .cc-tip {
    margin-bottom: var(--cc-space-sm);
  }
}

/* 兩個短欄位並排，窄時一欄 */
.cc-dialog-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 0 var(--cc-space-md);
}

/* 欄位群組（例：範例文案）：fieldset 去掉預設外框，legend 當小標 */
.cc-dialog-group {
  display: grid;
  gap: var(--cc-space-xs);
  min-width: 0;
  margin: var(--cc-space-sm) 0 0;
  padding: 0;
  border: none;

  legend {
    padding: 0;
    margin-bottom: var(--cc-space-sm);
    font: var(--mat-sys-title-small);
    font-size: 1rem;
    font-weight: 700;
  }
}""", "scss", path="src/styles.scss（在最後加入）") +
     points(
        "對話框的寬度在 <code>dialog.open()</code> 設定（固定寬度＋<code>maxWidth: '95vw'</code>），表單只填滿內容區。不在 CSS 用 <code>vw</code> 算寬度：內容區出現捲軸時會少 15px，手機上會多出水平捲軸。",
        "「共 N 筆」加上 <code>aria-live</code>，篩選後螢幕閱讀器會念出新的筆數。停用的列用 <code>on-surface-variant</code> 讓文字變淡，不用 <code>opacity</code>，對比才夠。") +
     code("""import { HttpErrorResponse } from '@angular/common/http';
import { Component, Injector, afterNextRender, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatCheckboxModule } from '@angular/material/checkbox';
import { MAT_DIALOG_DATA, MatDialogModule, MatDialogRef } from '@angular/material/dialog';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';

import { CategoryService } from '../../../core/api/category.service';
import { Category, CategoryRequest } from '../../../core/api/models';
import { applyServerErrors } from '../../../core/http/form-errors';

/**
 * 新增或編輯品類的對話框。data 是要編輯的品類；新增時為 null。儲存成功回傳 true。
 * 版面用 styles.scss 的 .cc-dialog-form（三個後台對話框共用），所以這裡沒有自己的樣式。
 */
@Component({
  selector: 'cc-category-form-dialog',
  imports: [ReactiveFormsModule, MatDialogModule, MatFormFieldModule, MatInputModule, MatCheckboxModule, MatButtonModule],
  templateUrl: './category-form-dialog.component.html',
})
export class CategoryFormDialogComponent {
  private readonly categoryService = inject(CategoryService);
  private readonly dialogRef = inject(MatDialogRef<CategoryFormDialogComponent>);
  private readonly injector = inject(Injector);
  readonly category = inject<Category | null>(MAT_DIALOG_DATA);
  readonly saving = signal(false);
  /** 後端回傳、但對不到欄位的錯誤訊息，顯示在表單最下方 */
  readonly otherErrors = signal<string[]>([]);

  readonly form = inject(FormBuilder).nonNullable.group({
    code: [this.category?.code ?? '', [Validators.required, Validators.pattern(/^[A-Z][A-Z0-9_]{1,29}$/)]],
    name: [this.category?.name ?? '', [Validators.required, Validators.maxLength(50)]],
    legalSummary: [this.category?.legalSummary ?? ''],
    brandGuide: [this.category?.brandGuide ?? ''],
    enabled: [this.category?.enabled ?? true],
  });

  save(): void {
    if (this.form.invalid) {
      this.form.markAllAsTouched();
      this.focusFirstInvalid();
      return;
    }
    const v = this.form.getRawValue();
    const request: CategoryRequest = { ...v, legalSummary: v.legalSummary || null, brandGuide: v.brandGuide || null };
    const action = this.category
      ? this.categoryService.update(this.category.id, request)
      : this.categoryService.create(request);
    this.saving.set(true);
    this.otherErrors.set([]);
    action.subscribe({
      next: () => this.dialogRef.close(true),
      error: (error: HttpErrorResponse) => {
        this.saving.set(false);
        this.otherErrors.set(applyServerErrors(this.form, error));
        this.focusFirstInvalid();
      },
    });
  }

  /** 把游標放到第一個有錯的欄位，鍵盤與螢幕閱讀器使用者才知道要改哪裡 */
  private focusFirstInvalid(): void {
    afterNextRender(
      () => document.querySelector<HTMLElement>('#category-form .ng-invalid:is(input, textarea, mat-select)')?.focus(),
      { injector: this.injector },
    );
  }
}""", "typescript", path="src/app/features/admin/category-form-dialog/category-form-dialog.component.ts") +
     code("""<h2 mat-dialog-title>{{ category ? '編輯品類' : '新增品類' }}</h2>
<mat-dialog-content>
  <form class="cc-dialog-form" [formGroup]="form" id="category-form" (ngSubmit)="save()" novalidate>
    <p class="cc-tip">標 * 的欄位必填。規範文字會直接交給 AI 參考，寫得越具體越好。</p>
    <div class="cc-dialog-row">
      <mat-form-field appearance="outline" subscriptSizing="dynamic">
        <mat-label>代碼</mat-label>
        <input matInput id="category-code" formControlName="code" placeholder="COSMETIC" autocomplete="off" />
        <mat-hint>大寫英文、數字與底線</mat-hint>
        @if (form.controls.code.hasError('required')) {
          <mat-error>請輸入代碼</mat-error>
        } @else if (form.controls.code.hasError('pattern')) {
          <mat-error>只能用大寫英文、數字與底線，2～30 字</mat-error>
        }
        @if (form.controls.code.getError('server'); as msg) {
          <mat-error>{{ msg }}</mat-error>
        }
      </mat-form-field>
      <mat-form-field appearance="outline">
        <mat-label>名稱</mat-label>
        <input matInput id="category-name" formControlName="name" autocomplete="off" />
        <mat-hint align="end">{{ form.controls.name.value.length }} / 50</mat-hint>
        @if (form.controls.name.hasError('required')) {
          <mat-error>請輸入名稱</mat-error>
        } @else if (form.controls.name.hasError('maxlength')) {
          <mat-error>名稱最多 50 字</mat-error>
        }
        @if (form.controls.name.getError('server'); as msg) {
          <mat-error>{{ msg }}</mat-error>
        }
      </mat-form-field>
    </div>
    <mat-form-field appearance="outline" subscriptSizing="dynamic">
      <mat-label>法規摘要</mat-label>
      <textarea matInput id="category-legal" formControlName="legalSummary" rows="5"></textarea>
      <mat-hint>給 AI 語意判斷與生成文案使用</mat-hint>
    </mat-form-field>
    <mat-form-field appearance="outline" subscriptSizing="dynamic">
      <mat-label>品牌規範</mat-label>
      <textarea matInput id="category-brand" formControlName="brandGuide" rows="4"></textarea>
      <mat-hint>語氣、字數、禁用詞</mat-hint>
    </mat-form-field>
    <mat-checkbox id="category-enabled" formControlName="enabled">啟用</mat-checkbox>
    @for (msg of otherErrors(); track msg) {
      <p class="cc-error" role="alert">{{ msg }}</p>
    }
  </form>
</mat-dialog-content>
<mat-dialog-actions align="end">
  <button mat-button type="button" mat-dialog-close>取消</button>
  <button mat-flat-button type="submit" form="category-form" [disabled]="saving()">
    {{ saving() ? '儲存中…' : '儲存' }}
  </button>
</mat-dialog-actions>""", "xml", path="src/app/features/admin/category-form-dialog/category-form-dialog.component.html") +
     WP.f(f"{A}/features/admin/category-list/category-list.component.ts", "typescript", "修改") +
     WP.f(f"{A}/features/admin/category-list/category-list.component.html", "xml", "修改") +
     points(
        "對話框用 <code>MAT_DIALOG_DATA</code> 接收要編輯的資料，關閉時回傳 true 代表有儲存，列表才重新載入。",
        """表單外的送出按鈕用 <code>form="category-form"</code> 指定要送出哪個表單。""",
        "後端回傳的錯誤如果對不到任何欄位，<code>applyServerErrors()</code> 會回傳這些訊息，顯示在表單最下方（<code>otherErrors</code>）；有錯時焦點移到第一個有錯的欄位。",
        "列表的每一列加上「編輯」按鈕；按鈕文字後面接一段只給螢幕閱讀器的品類名稱，念起來是「編輯「食品」」，不會整排都只念「編輯」。") +
     code(""".busy-slot {
  height: 4px;
}

.actions {
  text-align: end;
}

/* 手機寬度：編輯按鈕靠右（放進第 2 章的 @container 區塊裡） */
@container (max-width: 560px) {
  .actions {
    margin-left: auto;
  }
}""", "scss", path="src/app/features/admin/category-list/category-list.component.scss（加入）")),

    ("rules", "法規規則與 CSV 匯入", WP.f(f"{A}/features/admin/rule-form-dialog/rule-form-dialog.component.ts", "typescript") +
     WP.f(f"{A}/features/admin/rule-form-dialog/rule-form-dialog.component.html", "xml") +
     WP.f(f"{A}/features/admin/rule-list/rule-list.component.ts", "typescript") +
     WP.f(f"{A}/features/admin/rule-list/rule-list.component.html", "xml") +
     WP.f(f"{A}/features/admin/rule-list/rule-list.component.scss", "scss") +
     points(
        "搜尋 pattern 在前端用 computed 篩選，規則數量不多不用打 API。",
        "file input 選完後把 <code>value</code> 清空，同一個檔案才能再選一次。",
        "上傳中按鈕停用，避免重複匯入；上傳失敗的訊息由攔截器顯示，這裡只要把按鈕恢復。",
        "比對方式（KEYWORD、REGEX）、風險等級都顯示中文標籤；白名單用第 10 章風險標籤的 <code>ALLOW</code>。")),

    ("templates", "文案模板", shot("admin-template.png", "編輯模板：顯示可用的佔位符") +
     WP.f(f"{A}/features/admin/template-form-dialog/template-form-dialog.component.ts", "typescript") +
     WP.f(f"{A}/features/admin/template-form-dialog/template-form-dialog.component.html", "xml") +
     WP.f(f"{A}/features/admin/template-list/template-list.component.ts", "typescript") +
     WP.f(f"{A}/features/admin/template-list/template-list.component.html", "xml") +
     WP.f(f"{A}/features/admin/template-list/template-list.component.scss", "scss") +
     points(
        "樣式從元件的 <code>styles</code> 內嵌改成獨立的 .scss 檔：加了手機排版後內容變多，分開比較好讀。",
        "範例文案新增後游標移到新的欄位；刪除後焦點移到前一篇，全部刪光就移到「新增範例」，焦點不會留在已經消失的按鈕上。")),

    ("routes", "路由與建置設定", WP.f(f"{A}/app.routes.ts", "typescript", "修改") +
     points(
        "頁面變多後首次載入的程式超過 500kB，<code>angular.json</code> 的 production budgets 把 initial 的警告上限調到 800kB。")),

    ("test", "測試", W18.f(f"{A}/features/admin/rule-list/rule-list.component.spec.ts", "typescript") +
     W18.f(f"{A}/features/admin/template-form-dialog/template-form-dialog.component.spec.ts", "typescript") +
     W18.f(f"{A}/features/admin/category-list/category-list.component.spec.ts", "typescript", "修改") +
     term("npm test -- --watch=false") +
     check("<p>全部通過。</p>")),

    ("run", "驗證「品類通用」", check("<p>admin 登入 → 後台：品類 → 新增「COSMETIC 化粧品」→ 到商品表單，品類下拉立即出現化粧品，前端一行程式都沒改（前端 SPEC 第 8 節驗收）。</p>")),

    ("commit", "提交到 Git", term("""git checkout -b feature/admin-pages
git add .
git commit -m "feat: 後台頁面（品類、法規規則與 CSV 匯入、文案模板）"
git push -u origin feature/admin-pages""")),

]
