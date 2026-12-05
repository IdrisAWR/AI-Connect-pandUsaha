<?php

use App\Http\Controllers\ConsultationController;
use App\Http\Controllers\GuestChatController;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Route;
use Inertia\Inertia;

Route::get('/', function (Request $request) {
    if ($request->user()) {
        return to_route('dashboard');
    }

    return $request->cookie('seen_welcome') && ! $request->boolean('intro') ? to_route('guest.chat') : Inertia::render('welcome');
})->name('home');

Route::get('ketentuan', fn () => Inertia::render('legal/terms'))->name('terms');
Route::get('privasi', fn () => Inertia::render('legal/privacy'))->name('privacy');

Route::middleware('guest')->group(function () {
    Route::get('chat', [GuestChatController::class, 'show'])->name('guest.chat');
    // The session lock stops parallel requests from slipping past the free quota.
    Route::post('chat', [GuestChatController::class, 'send'])->middleware('throttle:guest-chat')->block(60, 10)->name('guest.send');
});

Route::middleware('auth')->group(function () {
    Route::get('dashboard', [ConsultationController::class, 'create'])->name('dashboard');

    Route::get('panduan/{topic}', fn (string $topic) => Inertia::render('guides/show', [
        'guide' => config("guides.$topic"),
        'writtenAt' => config('guides.written_at'),
    ]))->whereIn('topic', ['perizinan', 'pajak'])->name('guides.show');

    Route::controller(ConsultationController::class)->prefix('konsultasi')->name('consultations.')->group(function () {
        Route::post('/', 'store')->middleware('throttle:ai')->name('store');
        Route::get('{consultation}', 'show')->name('show');
        Route::post('{consultation}/pesan', 'message')->middleware('throttle:ai')->name('message');
        Route::post('{consultation}/ringkasan', 'summarize')->middleware('throttle:ai')->name('summarize');
        Route::delete('{consultation}', 'destroy')->name('destroy');
    });
});

require __DIR__.'/settings.php';
require __DIR__.'/auth.php';
