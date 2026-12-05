<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Support\Str;

class Consultation extends Model
{
    protected $fillable = ['messages', 'summary'];

    // The `answers` column is left over from the step-by-step flow; kept so old rows are not destroyed.
    protected $attributes = ['answers' => '[]', 'messages' => '[]'];

    protected $appends = ['title'];

    protected $hidden = ['answers', 'saved_at'];

    protected function casts(): array
    {
        return ['answers' => 'array', 'messages' => 'array', 'summary' => 'array'];
    }

    public function getTitleAttribute(): string
    {
        $first = $this->messages[0]['text'] ?? $this->answers['topic'] ?? __('Chat baru');

        return Str::limit($first, 40);
    }
}
